// =============================================================================
//  Gltf.cpp — glTF 2.0 into ModelData (worker thread), ModelData into a
//  Model (main thread). See engine/Gltf.h for what is and is not supported.
//
//  READING AN ATTRIBUTE ("accessor")
//    glTF stores vertex data in BUFFERS (raw bytes), sliced by BUFFER VIEWS,
//    read through ACCESSORS: "count elements of type VEC3 of FLOAT, starting
//    at byte offset o, one every `stride` bytes". Integers may be
//    "normalised" (a byte 0..255 means 0..1). readFloats() handles all of
//    that and checks every range against the buffer's real size first, so a
//    damaged file is an error message, not a read past the end of memory.
// =============================================================================

#include "playground/engine/Gltf.h"

#include "playground/core/Log.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <format>
#include <limits>
#include <map>
#include <numeric>
#include <optional>
#include <utility>

#include <glm/ext/matrix_transform.hpp>
#include <glm/geometric.hpp>
#include <glm/gtc/quaternion.hpp>
#include <glm/gtc/type_ptr.hpp>
#include <glm/mat4x4.hpp>

#include <stb_image.h>   // declarations only; the code is in GltfImplementation.cpp
#include <tiny_gltf.h>

namespace playground::engine {

using log::Category;

namespace {

// --- Images ----------------------------------------------------------------------

// tinygltf's hook for image bytes (embedded, in a buffer, or a file). Always
// decodes to RGBA, 8 bits per channel, whatever the file has: the renderer
// takes one pixel format. Runs on the worker thread that decodes the model;
// stb_image keeps its error message per thread.
bool decodeImage(tinygltf::Image* image, const int index, std::string* error, std::string* /*warning*/,
                 int /*requestedWidth*/, int /*requestedHeight*/, const unsigned char* bytes, int size,
                 void* /*user*/) {
  int width = 0;
  int height = 0;
  int channels = 0;
  stbi_uc* pixels = stbi_load_from_memory(bytes, size, &width, &height, &channels, 4);
  if (pixels == nullptr) {
    if (error != nullptr) {
      *error += std::format("image {} (\"{}\") could not be decoded: {}\n", index, image->name, stbi_failure_reason());
    }
    return false;
  }
  image->width = width;
  image->height = height;
  image->component = 4;
  image->bits = 8;
  image->pixel_type = TINYGLTF_COMPONENT_TYPE_UNSIGNED_BYTE;
  image->image.assign(pixels, pixels + static_cast<usize>(width) * static_cast<usize>(height) * 4);
  stbi_image_free(pixels);
  return true;
}

// --- Accessors -------------------------------------------------------------------

struct Strided {
  const unsigned char* data = nullptr;
  usize stride = 0;
  usize count = 0;
};

// Where an accessor's elements are, after checking they lie inside its
// buffer view and the view inside its buffer.
Result<Strided> locate(const tinygltf::Model& model, const tinygltf::Accessor& accessor, usize elementSize,
                       std::string_view what) {
  if (accessor.bufferView < 0 || static_cast<usize>(accessor.bufferView) >= model.bufferViews.size()) {
    return fail(Errc::InvalidArgument, "{}: accessor has no valid buffer view", what);
  }
  const tinygltf::BufferView& view = model.bufferViews[static_cast<usize>(accessor.bufferView)];
  if (view.buffer < 0 || static_cast<usize>(view.buffer) >= model.buffers.size()) {
    return fail(Errc::InvalidArgument, "{}: buffer view {} has no valid buffer", what, accessor.bufferView);
  }
  const tinygltf::Buffer& buffer = model.buffers[static_cast<usize>(view.buffer)];
  const u64 viewEnd = u64{view.byteOffset} + view.byteLength;
  if (viewEnd > buffer.data.size()) {
    return fail(Errc::InvalidArgument, "{}: buffer view {} ends at byte {}, past its buffer's {} bytes", what,
                accessor.bufferView, viewEnd, buffer.data.size());
  }
  const usize stride = view.byteStride != 0 ? view.byteStride : elementSize;
  if (stride < elementSize) {
    return fail(Errc::InvalidArgument, "{}: stride {} is smaller than an element ({} bytes)", what, stride, elementSize);
  }
  const u64 begin = u64{view.byteOffset} + accessor.byteOffset;
  if (accessor.count > 0) {
    // (count - 1) * stride + elementSize, without overflowing on a nonsense count.
    const u64 room = viewEnd >= begin ? viewEnd - begin : 0;
    if (room < elementSize || (accessor.count - 1) > (room - elementSize) / stride) {
      return fail(Errc::InvalidArgument, "{}: {} elements of {} bytes (stride {}) do not fit in buffer view {}", what,
                  accessor.count, elementSize, stride, accessor.bufferView);
    }
  }
  return Strided{.data = buffer.data.data() + begin, .stride = stride, .count = accessor.count};
}

const tinygltf::Accessor* findAccessor(const tinygltf::Model& model, int index) {
  return index >= 0 && static_cast<usize>(index) < model.accessors.size() ? &model.accessors[static_cast<usize>(index)]
                                                                          : nullptr;
}

f32 readComponent(const unsigned char* p, int componentType, bool normalised) {
  switch (componentType) {
    case TINYGLTF_COMPONENT_TYPE_FLOAT: {
      f32 v = 0.0f;
      std::memcpy(&v, p, sizeof v);
      return v;
    }
    case TINYGLTF_COMPONENT_TYPE_UNSIGNED_BYTE: {
      const f32 v = static_cast<f32>(*p);
      return normalised ? v / 255.0f : v;
    }
    case TINYGLTF_COMPONENT_TYPE_BYTE: {
      i8 raw = 0;
      std::memcpy(&raw, p, 1);
      const f32 v = static_cast<f32>(raw);
      return normalised ? std::max(v / 127.0f, -1.0f) : v;
    }
    case TINYGLTF_COMPONENT_TYPE_UNSIGNED_SHORT: {
      u16 raw = 0;
      std::memcpy(&raw, p, 2);
      const f32 v = static_cast<f32>(raw);
      return normalised ? v / 65535.0f : v;
    }
    case TINYGLTF_COMPONENT_TYPE_SHORT: {
      i16 raw = 0;
      std::memcpy(&raw, p, 2);
      const f32 v = static_cast<f32>(raw);
      return normalised ? std::max(v / 32767.0f, -1.0f) : v;
    }
    default:
      return 0.0f;  // rejected by readFloats before it gets here
  }
}

// Accessor `index` as `count` elements of N floats.
template <usize N>
Result<std::vector<std::array<f32, N>>> readFloats(const tinygltf::Model& model, int index, std::string_view what) {
  const tinygltf::Accessor* accessor = findAccessor(model, index);
  if (accessor == nullptr) return fail(Errc::InvalidArgument, "{}: no accessor {}", what, index);
  if (accessor->sparse.isSparse) return fail(Errc::Unsupported, "{}: sparse accessors are not supported", what);
  if (tinygltf::GetNumComponentsInType(static_cast<u32>(accessor->type)) != static_cast<int>(N)) {
    return fail(Errc::InvalidArgument, "{}: expected {} components per element", what, N);
  }
  const int componentSize = tinygltf::GetComponentSizeInBytes(static_cast<u32>(accessor->componentType));
  if (componentSize <= 0 || accessor->componentType == TINYGLTF_COMPONENT_TYPE_UNSIGNED_INT ||
      accessor->componentType == TINYGLTF_COMPONENT_TYPE_DOUBLE) {
    return fail(Errc::InvalidArgument, "{}: component type {} cannot hold vertex data", what, accessor->componentType);
  }
  auto located = locate(model, *accessor, static_cast<usize>(componentSize) * N, what);
  if (!located) return tl::unexpected(std::move(located.error()));

  std::vector<std::array<f32, N>> values(located->count);
  for (usize i = 0; i < located->count; ++i) {
    const unsigned char* element = located->data + i * located->stride;
    for (usize c = 0; c < N; ++c) {
      values[i][c] = readComponent(element + c * static_cast<usize>(componentSize), accessor->componentType,
                                   accessor->normalized);
    }
  }
  return values;
}

Result<std::vector<u32>> readIndices(const tinygltf::Model& model, int index, std::string_view what) {
  const tinygltf::Accessor* accessor = findAccessor(model, index);
  if (accessor == nullptr) return fail(Errc::InvalidArgument, "{}: no index accessor {}", what, index);
  if (accessor->sparse.isSparse) return fail(Errc::Unsupported, "{}: sparse accessors are not supported", what);
  if (accessor->type != TINYGLTF_TYPE_SCALAR) return fail(Errc::InvalidArgument, "{}: indices must be scalars", what);
  usize size = 0;
  switch (accessor->componentType) {
    case TINYGLTF_COMPONENT_TYPE_UNSIGNED_BYTE: size = 1; break;
    case TINYGLTF_COMPONENT_TYPE_UNSIGNED_SHORT: size = 2; break;
    case TINYGLTF_COMPONENT_TYPE_UNSIGNED_INT: size = 4; break;
    default: return fail(Errc::InvalidArgument, "{}: indices of component type {}", what, accessor->componentType);
  }
  auto located = locate(model, *accessor, size, what);
  if (!located) return tl::unexpected(std::move(located.error()));
  std::vector<u32> indices(located->count);
  for (usize i = 0; i < located->count; ++i) {
    const unsigned char* p = located->data + i * located->stride;
    if (size == 1) {
      indices[i] = *p;
    } else if (size == 2) {
      u16 v = 0;
      std::memcpy(&v, p, 2);
      indices[i] = v;
    } else {
      std::memcpy(&indices[i], p, 4);
    }
  }
  return indices;
}

// --- Normals and tangents --------------------------------------------------------

glm::vec3 safeNormalise(glm::vec3 v, glm::vec3 fallback) {
  const f32 length = glm::length(v);
  return length > 1e-12f ? v / length : fallback;
}

// Any unit vector at right angles to n.
glm::vec3 perpendicular(glm::vec3 n) {
  const glm::vec3 other = std::fabs(n.x) < 0.9f ? glm::vec3(1.0f, 0.0f, 0.0f) : glm::vec3(0.0f, 1.0f, 0.0f);
  return glm::normalize(glm::cross(other, n));
}

// Flat normals, as glTF requires when a primitive has none: every triangle
// gets its own three vertices (shared corners are split), all with the
// triangle's face normal.
void makeFlatNormals(render::MeshData& mesh) {
  std::vector<render::Vertex> split;
  split.reserve(mesh.indices.size());
  for (usize t = 0; t + 2 < mesh.indices.size(); t += 3) {
    render::Vertex a = mesh.vertices[mesh.indices[t]];
    render::Vertex b = mesh.vertices[mesh.indices[t + 1]];
    render::Vertex c = mesh.vertices[mesh.indices[t + 2]];
    const glm::vec3 n = safeNormalise(glm::cross(b.position - a.position, c.position - a.position), {0.0f, 0.0f, 1.0f});
    a.normal = b.normal = c.normal = n;
    split.push_back(a);
    split.push_back(b);
    split.push_back(c);
  }
  mesh.vertices = std::move(split);
  mesh.indices.resize(mesh.vertices.size());
  std::iota(mesh.indices.begin(), mesh.indices.end(), 0u);
}

// Tangents from texture coordinates. For each triangle, the directions in
// which u and v grow across its surface; summed per vertex, then made
// perpendicular to the normal (Lengyel's method).
//
// glTF's v runs DOWN the image while a normal map's green (+y) means "up
// the image", so the bitangent the map expects is the direction v SHRINKS:
// hence the -v below. w records whether that bitangent agrees with
// cross(normal, tangent) (+1) or the texture is mirrored (-1).
void makeTangents(render::MeshData& mesh) {
  std::vector<glm::vec3> tangents(mesh.vertices.size(), glm::vec3(0.0f));
  std::vector<glm::vec3> bitangents(mesh.vertices.size(), glm::vec3(0.0f));
  for (usize t = 0; t + 2 < mesh.indices.size(); t += 3) {
    const u32 i0 = mesh.indices[t];
    const u32 i1 = mesh.indices[t + 1];
    const u32 i2 = mesh.indices[t + 2];
    const render::Vertex& a = mesh.vertices[i0];
    const render::Vertex& b = mesh.vertices[i1];
    const render::Vertex& c = mesh.vertices[i2];
    const glm::vec3 e1 = b.position - a.position;
    const glm::vec3 e2 = c.position - a.position;
    const glm::vec2 d1{b.uv.x - a.uv.x, -(b.uv.y - a.uv.y)};
    const glm::vec2 d2{c.uv.x - a.uv.x, -(c.uv.y - a.uv.y)};
    const f32 det = d1.x * d2.y - d2.x * d1.y;
    if (std::fabs(det) < 1e-12f) continue;  // no texture stretch to follow (all corners at one uv)
    const f32 r = 1.0f / det;
    const glm::vec3 tangent = (e1 * d2.y - e2 * d1.y) * r;
    const glm::vec3 bitangent = (e2 * d1.x - e1 * d2.x) * r;
    for (const u32 i : {i0, i1, i2}) {
      tangents[i] += tangent;
      bitangents[i] += bitangent;
    }
  }
  for (usize i = 0; i < mesh.vertices.size(); ++i) {
    render::Vertex& v = mesh.vertices[i];
    glm::vec3 t = tangents[i] - v.normal * glm::dot(v.normal, tangents[i]);
    t = glm::length(t) > 1e-12f ? glm::normalize(t) : perpendicular(v.normal);
    const f32 w = glm::dot(glm::cross(v.normal, t), bitangents[i]) < 0.0f ? -1.0f : 1.0f;
    v.tangent = glm::vec4(t, w);
  }
}

// --- Nodes -----------------------------------------------------------------------

glm::mat4 localTransform(const tinygltf::Node& node) {
  if (node.matrix.size() == 16) {
    std::array<f32, 16> m{};
    for (usize i = 0; i < 16; ++i) m[i] = static_cast<f32>(node.matrix[i]);
    return glm::make_mat4(m.data());  // column-major, as glTF stores it
  }
  glm::mat4 result(1.0f);
  if (node.translation.size() == 3) {
    result = glm::translate(result, {static_cast<f32>(node.translation[0]), static_cast<f32>(node.translation[1]),
                                     static_cast<f32>(node.translation[2])});
  }
  if (node.rotation.size() == 4) {  // glTF: x, y, z, w; glm::quat's constructor: w, x, y, z
    const glm::quat q(static_cast<f32>(node.rotation[3]), static_cast<f32>(node.rotation[0]),
                      static_cast<f32>(node.rotation[1]), static_cast<f32>(node.rotation[2]));
    result *= glm::mat4_cast(glm::normalize(q));
  }
  if (node.scale.size() == 3) {
    result = glm::scale(result, {static_cast<f32>(node.scale[0]), static_cast<f32>(node.scale[1]),
                                 static_cast<f32>(node.scale[2])});
  }
  return result;  // T * R * S
}

NodeTransform restTransform(const tinygltf::Node& node) {
  NodeTransform t;
  if (node.matrix.size() == 16) {
    std::array<f32, 16> m{};
    for (usize i = 0; i < 16; ++i) m[i] = static_cast<f32>(node.matrix[i]);
    const glm::mat4 nodeMatrix = glm::make_mat4(m.data());
    t.translation = glm::vec3(nodeMatrix[3]);
    t.scale = {glm::length(glm::vec3(nodeMatrix[0])), glm::length(glm::vec3(nodeMatrix[1])), glm::length(glm::vec3(nodeMatrix[2]))};
    const glm::mat3 rotation{glm::vec3(nodeMatrix[0]) / std::max(t.scale.x, 1e-12f), glm::vec3(nodeMatrix[1]) / std::max(t.scale.y, 1e-12f),
                       glm::vec3(nodeMatrix[2]) / std::max(t.scale.z, 1e-12f)};
    t.rotation = glm::normalize(glm::quat_cast(rotation));
    return t;
  }
  if (node.translation.size() == 3) {
    t.translation = {static_cast<f32>(node.translation[0]), static_cast<f32>(node.translation[1]),
                     static_cast<f32>(node.translation[2])};
  }
  if (node.rotation.size() == 4) {
    t.rotation = glm::normalize(glm::quat(static_cast<f32>(node.rotation[3]), static_cast<f32>(node.rotation[0]),
                                          static_cast<f32>(node.rotation[1]), static_cast<f32>(node.rotation[2])));
  }
  if (node.scale.size() == 3) {
    t.scale = {static_cast<f32>(node.scale[0]), static_cast<f32>(node.scale[1]), static_cast<f32>(node.scale[2])};
  }
  return t;
}

class Decoder {
 public:
  Decoder(const tinygltf::Model& gltf, std::string fileName, GltfOptions options)
      : gltf_(gltf), file_(std::move(fileName)), options_(options) {}

  Result<ModelData> run() {
    if (Status s = images(); !s) return tl::unexpected(std::move(s.error()));
    if (Status s = materials(); !s) return tl::unexpected(std::move(s.error()));
    if (Status s = meshes(); !s) return tl::unexpected(std::move(s.error()));
    if (Status s = nodes(); !s) return tl::unexpected(std::move(s.error()));
    if (Status s = skins(); !s) return tl::unexpected(std::move(s.error()));
    if (Status s = animations(); !s) return tl::unexpected(std::move(s.error()));
    if (Status s = scene(); !s) return tl::unexpected(std::move(s.error()));
    if (out_.draws.empty() && out_.animations.empty()) {
      return fail(Errc::InvalidArgument, "glTF \"{}\" has no triangles to draw and no animations", file_);
    }
    return std::move(out_);
  }

 private:
  Status images() {
    for (const tinygltf::Image& image : gltf_.images) {
      render::ImageData data;
      if (image.width > 0 && image.height > 0 && !image.image.empty()) {
        data.width = static_cast<u32>(image.width);
        data.height = static_cast<u32>(image.height);
        data.rgba.resize(image.image.size());
        std::memcpy(data.rgba.data(), image.image.data(), image.image.size());
        if (options_.maxTextureSize > 0) {
          while (data.width > options_.maxTextureSize || data.height > options_.maxTextureSize) data = halveImage(data);
        }
      } else {
        log::warn(Category::Engine, "glTF \"{}\": image \"{}\" has no pixels (missing file?); its textures use defaults",
                  file_, image.uri.empty() ? image.name : image.uri);
      }
      out_.images.push_back(std::move(data));
    }
    return {};
  }

  // A material's texture slot -> an image index, or -1 for none.
  i32 imageOf(int textureIndex, int texCoord, std::string_view material, std::string_view slot) {
    if (textureIndex < 0) return -1;
    if (static_cast<usize>(textureIndex) >= gltf_.textures.size()) {
      log::warn(Category::Engine, "glTF \"{}\": material \"{}\" {} names texture {}, which does not exist", file_,
                material, slot, textureIndex);
      return -1;
    }
    const int source = gltf_.textures[static_cast<usize>(textureIndex)].source;
    if (source < 0 || static_cast<usize>(source) >= out_.images.size() ||
        out_.images[static_cast<usize>(source)].rgba.empty()) {
      return -1;
    }
    if (texCoord != 0) {
      log::warn(Category::Engine, "glTF \"{}\": material \"{}\" {} uses texture coordinate set {}; only set 0 is read",
                file_, material, slot, texCoord);
    }
    return source;
  }

  Status materials() {
    for (const tinygltf::Material& m : gltf_.materials) {
      ModelData::MaterialData material{.name = m.name, .doubleSided = m.doubleSided};
      const auto& pbr = m.pbrMetallicRoughness;
      if (pbr.baseColorFactor.size() == 4) {
        material.baseColourFactor = {static_cast<f32>(pbr.baseColorFactor[0]), static_cast<f32>(pbr.baseColorFactor[1]),
                                     static_cast<f32>(pbr.baseColorFactor[2]), static_cast<f32>(pbr.baseColorFactor[3])};
      }
      material.metallicFactor = static_cast<f32>(pbr.metallicFactor);
      material.roughnessFactor = static_cast<f32>(pbr.roughnessFactor);
      material.normalScale = static_cast<f32>(m.normalTexture.scale);
      material.baseColourImage = imageOf(pbr.baseColorTexture.index, pbr.baseColorTexture.texCoord, m.name, "base colour");
      material.metallicRoughnessImage = imageOf(pbr.metallicRoughnessTexture.index,
                                                pbr.metallicRoughnessTexture.texCoord, m.name, "metallic-roughness");
      material.normalImage = imageOf(m.normalTexture.index, m.normalTexture.texCoord, m.name, "normal");
      material.emissiveImage = imageOf(m.emissiveTexture.index, m.emissiveTexture.texCoord, m.name, "emissive");
      if (m.emissiveFactor.size() == 3) {
        material.emissiveFactor = {static_cast<f32>(m.emissiveFactor[0]), static_cast<f32>(m.emissiveFactor[1]),
                                   static_cast<f32>(m.emissiveFactor[2])};
      }
      // KHR_materials_emissive_strength: emissiveFactor is capped at 1, so
      // glTF scales it by this for lamps brighter than white.
      if (const auto it = m.extensions.find("KHR_materials_emissive_strength"); it != m.extensions.end()) {
        const tinygltf::Value& strength = it->second.Get("emissiveStrength");
        if (strength.IsNumber()) material.emissiveFactor *= static_cast<f32>(strength.GetNumberAsDouble());
      }
      if (!m.alphaMode.empty() && m.alphaMode != "OPAQUE") {
        log::warn(Category::Engine, "glTF \"{}\": material \"{}\" has alpha mode {}; drawn opaque for now", file_,
                  m.name, m.alphaMode);
      }
      out_.materials.push_back(std::move(material));
    }
    // glTF's default material, for primitives that name none: white,
    // metallic 1, roughness 1.
    out_.materials.push_back({.name = "default"});
    return {};
  }

  Status meshes() {
    meshPrimitives_.resize(gltf_.meshes.size());
    for (usize m = 0; m < gltf_.meshes.size(); ++m) {
      const tinygltf::Mesh& mesh = gltf_.meshes[m];
      for (usize p = 0; p < mesh.primitives.size(); ++p) {
        const std::string name = std::format("{}/{}", mesh.name.empty() ? std::format("mesh{}", m) : mesh.name, p);
        auto primitive = convert(mesh.primitives[p], name);
        if (!primitive) return tl::unexpected(std::move(primitive.error()));
        if (!*primitive) continue;  // skipped, with a warning
        meshPrimitives_[m].push_back(static_cast<u32>(out_.primitives.size()));
        out_.primitives.push_back(std::move(**primitive));
      }
    }
    return {};
  }

  // A primitive as a MeshData; an empty optional if it is skipped.
  Result<std::optional<ModelData::Primitive>> convert(const tinygltf::Primitive& primitive, const std::string& name) {
    const std::string what = std::format("glTF \"{}\" primitive {}", file_, name);
    if (primitive.mode != TINYGLTF_MODE_TRIANGLES && primitive.mode != -1) {
      log::warn(Category::Engine, "{}: drawing mode {} is not triangles; skipped", what, primitive.mode);
      return std::optional<ModelData::Primitive>{};
    }
    const auto attribute = [&](const char* key) {
      const auto it = primitive.attributes.find(key);
      return it == primitive.attributes.end() ? -1 : it->second;
    };
    if (attribute("POSITION") < 0) {
      log::warn(Category::Engine, "{}: no POSITION attribute; skipped", what);
      return std::optional<ModelData::Primitive>{};
    }

    auto positions = readFloats<3>(gltf_, attribute("POSITION"), what + " POSITION");
    if (!positions) return tl::unexpected(std::move(positions.error()));
    const usize count = positions->size();
    if (count == 0) return std::optional<ModelData::Primitive>{};

    ModelData::Primitive out{.name = name};
    render::MeshData& mesh = out.mesh;
    mesh.vertices.resize(count);
    for (usize i = 0; i < count; ++i) {
      mesh.vertices[i].position = {(*positions)[i][0], (*positions)[i][1], (*positions)[i][2]};
      out.bounds.add(mesh.vertices[i].position);
    }
    // Optional attributes must have one element per vertex.
    const auto sameCount = [&](usize n, const char* key) -> Status {
      if (n == count) return {};
      return fail(Errc::InvalidArgument, "{}: {} has {} elements for {} positions", what, key, n, count);
    };
    const bool hasNormals = attribute("NORMAL") >= 0;
    if (hasNormals) {
      auto normals = readFloats<3>(gltf_, attribute("NORMAL"), what + " NORMAL");
      if (!normals) return tl::unexpected(std::move(normals.error()));
      if (Status s = sameCount(normals->size(), "NORMAL"); !s) return tl::unexpected(std::move(s.error()));
      for (usize i = 0; i < count; ++i) {
        mesh.vertices[i].normal = safeNormalise({(*normals)[i][0], (*normals)[i][1], (*normals)[i][2]}, {0, 0, 1});
      }
    }
    // Tangents only count with normals: without them, glTF says to ignore them.
    const bool hasTangents = hasNormals && attribute("TANGENT") >= 0;
    if (hasTangents) {
      auto tangents = readFloats<4>(gltf_, attribute("TANGENT"), what + " TANGENT");
      if (!tangents) return tl::unexpected(std::move(tangents.error()));
      if (Status s = sameCount(tangents->size(), "TANGENT"); !s) return tl::unexpected(std::move(s.error()));
      for (usize i = 0; i < count; ++i) {
        const auto& t = (*tangents)[i];
        mesh.vertices[i].tangent = {safeNormalise({t[0], t[1], t[2]}, perpendicular(mesh.vertices[i].normal)),
                                    t[3] < 0.0f ? -1.0f : 1.0f};
      }
    }
    if (attribute("TEXCOORD_0") >= 0) {
      auto uvs = readFloats<2>(gltf_, attribute("TEXCOORD_0"), what + " TEXCOORD_0");
      if (!uvs) return tl::unexpected(std::move(uvs.error()));
      if (Status s = sameCount(uvs->size(), "TEXCOORD_0"); !s) return tl::unexpected(std::move(s.error()));
      for (usize i = 0; i < count; ++i) mesh.vertices[i].uv = {(*uvs)[i][0], (*uvs)[i][1]};
    }

    // Skinning: the four joints and weights of each vertex (JOINTS_0,
    // WEIGHTS_0), the weights made to add up to 1.
    if (attribute("JOINTS_0") >= 0 && attribute("WEIGHTS_0") >= 0) {
      auto joints = readFloats<4>(gltf_, attribute("JOINTS_0"), what + " JOINTS_0");
      if (!joints) return tl::unexpected(std::move(joints.error()));
      if (Status s = sameCount(joints->size(), "JOINTS_0"); !s) return tl::unexpected(std::move(s.error()));
      auto weights = readFloats<4>(gltf_, attribute("WEIGHTS_0"), what + " WEIGHTS_0");
      if (!weights) return tl::unexpected(std::move(weights.error()));
      if (Status s = sameCount(weights->size(), "WEIGHTS_0"); !s) return tl::unexpected(std::move(s.error()));
      mesh.skin.resize(count);
      for (usize i = 0; i < count; ++i) {
        glm::vec4 w((*weights)[i][0], (*weights)[i][1], (*weights)[i][2], (*weights)[i][3]);
        w = glm::max(w, glm::vec4(0.0f));
        const f32 total = w.x + w.y + w.z + w.w;
        w = total > 1e-6f ? w / total : glm::vec4(1.0f, 0.0f, 0.0f, 0.0f);
        render::SkinVertex& v = mesh.skin[i];
        u32 sum = 0;
        for (int k = 0; k < 4; ++k) {
          const f32 joint = (*joints)[i][static_cast<usize>(k)];
          if (joint < 0.0f || joint > 65535.0f) {
            return fail(Errc::InvalidArgument, "{}: JOINTS_0 holds joint {}", what, joint);
          }
          v.joints[k] = static_cast<u16>(joint);
          v.weights[k] = static_cast<u16>(std::lround(w[k] * 65535.0f));
          sum += v.weights[k];
        }
        // Rounding can leave the sum a step off 65535: the heaviest takes it.
        int heaviest = 0;
        for (int k = 1; k < 4; ++k) heaviest = v.weights[k] > v.weights[heaviest] ? k : heaviest;
        v.weights[heaviest] = static_cast<u16>(static_cast<i32>(v.weights[heaviest]) + (65535 - static_cast<i32>(sum)));
      }
    }

    if (primitive.indices >= 0) {
      auto indices = readIndices(gltf_, primitive.indices, what + " indices");
      if (!indices) return tl::unexpected(std::move(indices.error()));
      mesh.indices = std::move(*indices);
      for (const u32 index : mesh.indices) {
        if (index >= count) {
          return fail(Errc::InvalidArgument, "{}: index {} points past its {} vertices", what, index, count);
        }
      }
    } else {
      mesh.indices.resize(count);
      std::iota(mesh.indices.begin(), mesh.indices.end(), 0u);
    }
    if (mesh.indices.size() % 3 != 0) {
      return fail(Errc::InvalidArgument, "{}: {} indices is not a whole number of triangles", what,
                  mesh.indices.size());
    }
    if (mesh.indices.empty()) return std::optional<ModelData::Primitive>{};

    if (!hasNormals) makeFlatNormals(mesh);
    if (!hasTangents) makeTangents(mesh);

    if (primitive.material >= 0) {
      if (static_cast<usize>(primitive.material) >= gltf_.materials.size()) {
        return fail(Errc::InvalidArgument, "{}: material {} does not exist", what, primitive.material);
      }
      out.material = static_cast<u32>(primitive.material);
    } else {
      out.material = static_cast<u32>(out_.materials.size() - 1);  // the default
    }
    return std::optional<ModelData::Primitive>{std::move(out)};
  }

  // Every node, as the skeleton: names, parents, rest transforms, and an
  // order with each parent before its children.
  Status nodes() {
    Skeleton& skeleton = out_.skeleton;
    const usize n = gltf_.nodes.size();
    skeleton.names.resize(n);
    skeleton.parents.assign(n, -1);
    skeleton.rest.resize(n);
    for (usize i = 0; i < n; ++i) {
      const tinygltf::Node& node = gltf_.nodes[i];
      skeleton.names[i] = node.name.empty() ? std::format("node{}", i) : node.name;
      skeleton.rest[i] = restTransform(node);
      for (const int child : node.children) {
        if (child < 0 || static_cast<usize>(child) >= n) {
          return fail(Errc::InvalidArgument, "glTF \"{}\": node {} has child {}, which does not exist", file_, i, child);
        }
        if (skeleton.parents[static_cast<usize>(child)] >= 0) {
          return fail(Errc::InvalidArgument, "glTF \"{}\": node {} has two parents", file_, child);
        }
        skeleton.parents[static_cast<usize>(child)] = static_cast<i32>(i);
      }
    }
    // Parents first: from each root down. A node never reached is in a cycle.
    std::vector<bool> placed(n, false);
    for (usize i = 0; i < n; ++i) {
      if (skeleton.parents[i] >= 0) continue;
      std::vector<u32> stack{static_cast<u32>(i)};
      while (!stack.empty()) {
        const u32 node = stack.back();
        stack.pop_back();
        placed[node] = true;
        skeleton.order.push_back(node);
        for (const int child : gltf_.nodes[node].children) stack.push_back(static_cast<u32>(child));
      }
    }
    if (skeleton.order.size() != n) {
      return fail(Errc::InvalidArgument, "glTF \"{}\": the node tree has a cycle", file_);
    }
    return {};
  }

  Status skins() {
    for (usize i = 0; i < gltf_.skins.size(); ++i) {
      const tinygltf::Skin& skin = gltf_.skins[i];
      ModelData::SkinData out;
      for (const int joint : skin.joints) {
        if (joint < 0 || static_cast<usize>(joint) >= gltf_.nodes.size()) {
          return fail(Errc::InvalidArgument, "glTF \"{}\": skin {} names joint node {}, which does not exist", file_,
                      i, joint);
        }
        out.joints.push_back(static_cast<u32>(joint));
      }
      if (skin.inverseBindMatrices >= 0) {
        auto matrices =
            readFloats<16>(gltf_, skin.inverseBindMatrices, std::format("glTF \"{}\" skin {} inverse bind matrices", file_, i));
        if (!matrices) return tl::unexpected(std::move(matrices.error()));
        if (matrices->size() < out.joints.size()) {
          return fail(Errc::InvalidArgument, "glTF \"{}\": skin {} has {} inverse bind matrices for {} joints", file_,
                      i, matrices->size(), out.joints.size());
        }
        for (usize j = 0; j < out.joints.size(); ++j) out.inverseBind.push_back(glm::make_mat4((*matrices)[j].data()));
      } else {
        out.inverseBind.assign(out.joints.size(), glm::mat4(1.0f));  // glTF: identity when absent
      }
      out_.skins.push_back(std::move(out));
    }
    return {};
  }

  Status animations() {
    for (usize a = 0; a < gltf_.animations.size(); ++a) {
      const tinygltf::Animation& animation = gltf_.animations[a];
      AnimationClip clip{.name = animation.name.empty() ? std::format("animation{}", a) : animation.name};
      const std::string what = std::format("glTF \"{}\" animation \"{}\"", file_, clip.name);
      for (const tinygltf::AnimationChannel& channel : animation.channels) {
        AnimChannel out;
        if (channel.target_path == "translation") out.path = AnimPath::Translation;
        else if (channel.target_path == "rotation") out.path = AnimPath::Rotation;
        else if (channel.target_path == "scale") out.path = AnimPath::Scale;
        else continue;  // morph target weights: not supported
        if (channel.target_node < 0 || static_cast<usize>(channel.target_node) >= gltf_.nodes.size()) continue;
        if (channel.sampler < 0 || static_cast<usize>(channel.sampler) >= animation.samplers.size()) {
          return fail(Errc::InvalidArgument, "{}: a channel names sampler {}, which does not exist", what,
                      channel.sampler);
        }
        out.node = out_.skeleton.names[static_cast<usize>(channel.target_node)];
        const tinygltf::AnimationSampler& sampler = animation.samplers[static_cast<usize>(channel.sampler)];
        if (sampler.interpolation == "STEP") out.interpolation = AnimInterpolation::Step;
        else if (sampler.interpolation == "CUBICSPLINE") out.interpolation = AnimInterpolation::CubicSpline;
        else out.interpolation = AnimInterpolation::Linear;
        auto times = readFloats<1>(gltf_, sampler.input, what + " key times");
        if (!times) return tl::unexpected(std::move(times.error()));
        if (times->empty()) continue;
        for (const auto& t : *times) out.times.push_back(t[0]);
        for (usize k = 1; k < out.times.size(); ++k) {
          if (out.times[k] < out.times[k - 1]) return fail(Errc::InvalidArgument, "{}: key times go backwards", what);
        }
        const usize perKey = out.interpolation == AnimInterpolation::CubicSpline ? 3 : 1;
        if (out.path == AnimPath::Rotation) {
          auto values = readFloats<4>(gltf_, sampler.output, what + " rotations");
          if (!values) return tl::unexpected(std::move(values.error()));
          for (const auto& v : *values) out.values.emplace_back(v[0], v[1], v[2], v[3]);
        } else {
          auto values = readFloats<3>(gltf_, sampler.output, what + " values");
          if (!values) return tl::unexpected(std::move(values.error()));
          for (const auto& v : *values) out.values.emplace_back(v[0], v[1], v[2], 0.0f);
        }
        if (out.values.size() != out.times.size() * perKey) {
          return fail(Errc::InvalidArgument, "{}: {} values for {} keys", what, out.values.size(), out.times.size());
        }
        clip.duration = std::max(clip.duration, out.times.back());
        clip.channels.push_back(std::move(out));
      }
      out_.animations.push_back(std::move(clip));
    }
    return {};
  }

  Status scene() {
    std::vector<int> roots;
    if (!gltf_.scenes.empty()) {
      const usize chosen = gltf_.defaultScene >= 0 ? static_cast<usize>(gltf_.defaultScene) : 0;
      if (chosen >= gltf_.scenes.size()) {
        return fail(Errc::InvalidArgument, "glTF \"{}\": default scene {} does not exist", file_, chosen);
      }
      roots = gltf_.scenes[chosen].nodes;
    } else {
      // No scene: every node that is nobody's child is a root.
      std::vector<bool> isChild(gltf_.nodes.size(), false);
      for (const tinygltf::Node& node : gltf_.nodes) {
        for (const int child : node.children) {
          if (child >= 0 && static_cast<usize>(child) < isChild.size()) isChild[static_cast<usize>(child)] = true;
        }
      }
      for (usize i = 0; i < gltf_.nodes.size(); ++i) {
        if (!isChild[i]) roots.push_back(static_cast<int>(i));
      }
    }
    if (gltf_.nodes.empty()) {
      // Meshes and no nodes at all: show each mesh once, where it is.
      for (const std::vector<u32>& primitives : meshPrimitives_) {
        for (const u32 p : primitives) addDraw(p, glm::mat4(1.0f));
      }
      return {};
    }
    for (const int root : roots) {
      if (Status s = visit(root, glm::mat4(1.0f), 0); !s) return s;
    }
    return {};
  }

  Status visit(int index, const glm::mat4& parent, usize depth) {
    if (index < 0 || static_cast<usize>(index) >= gltf_.nodes.size()) {
      return fail(Errc::InvalidArgument, "glTF \"{}\": node {} does not exist", file_, index);
    }
    if (depth > gltf_.nodes.size()) {  // deeper than there are nodes: a node is its own ancestor
      return fail(Errc::InvalidArgument, "glTF \"{}\": the node tree has a cycle (through node {})", file_, index);
    }
    const tinygltf::Node& node = gltf_.nodes[static_cast<usize>(index)];
    const glm::mat4 world = parent * localTransform(node);
    if (node.mesh >= 0) {
      if (static_cast<usize>(node.mesh) >= meshPrimitives_.size()) {
        return fail(Errc::InvalidArgument, "glTF \"{}\": node {} names mesh {}, which does not exist", file_, index,
                    node.mesh);
      }
      // A skinned mesh is placed by its joints, not its node (glTF says to
      // ignore the node's transform): its vertices are in model space.
      const bool skinned = node.skin >= 0 && static_cast<usize>(node.skin) < out_.skins.size();
      for (const u32 p : meshPrimitives_[static_cast<usize>(node.mesh)]) {
        const bool hasWeights = !out_.primitives[p].mesh.skin.empty();
        addDraw(p, skinned && hasWeights ? glm::mat4(1.0f) : world, static_cast<u32>(index),
                skinned && hasWeights ? node.skin : -1);
      }
    }
    for (const int child : node.children) {
      if (Status s = visit(child, world, depth + 1); !s) return s;
    }
    return {};
  }

  void addDraw(u32 primitive, const glm::mat4& transform, u32 node = 0, i32 skin = -1) {
    out_.draws.push_back({.primitive = primitive, .transform = transform, .node = node, .skin = skin});
    if (skin < 0) {
      out_.bounds.add(out_.primitives[primitive].bounds.transformed(transform));
      return;
    }
    // A skinned mesh's vertices are only where they belong once its joints
    // place them: measure it as the rest pose bends it.
    if (restNodes_.empty()) modelTransforms(out_.skeleton, out_.skeleton.rest, restNodes_);
    const ModelData::SkinData& data = out_.skins[static_cast<usize>(skin)];
    std::vector<glm::mat4> palette(data.joints.size());
    for (usize j = 0; j < data.joints.size(); ++j) palette[j] = restNodes_[data.joints[j]] * data.inverseBind[j];
    const render::MeshData& mesh = out_.primitives[primitive].mesh;
    for (usize v = 0; v < mesh.vertices.size(); ++v) {
      const render::SkinVertex& w = mesh.skin[v];
      glm::mat4 m(0.0f);
      for (int k = 0; k < 4; ++k) {
        if (w.weights[k] == 0 || w.joints[k] >= palette.size()) continue;
        m += palette[w.joints[k]] * (static_cast<f32>(w.weights[k]) / 65535.0f);
      }
      out_.bounds.add(glm::vec3(m * glm::vec4(mesh.vertices[v].position, 1.0f)));
    }
  }

  const tinygltf::Model& gltf_;
  std::string file_;
  GltfOptions options_;
  ModelData out_;
  std::vector<std::vector<u32>> meshPrimitives_;  // glTF mesh -> our primitive indices
  std::vector<glm::mat4> restNodes_;               // every node in the rest pose (skinned bounds)
};

}  // namespace

// --- Decode (worker thread) -----------------------------------------------------

Result<render::ImageData> decodeImageFile(std::span<const std::byte> file, const std::filesystem::path& path) {
  int width = 0, height = 0, channels = 0;
  stbi_uc* pixels = stbi_load_from_memory(reinterpret_cast<const stbi_uc*>(file.data()), static_cast<int>(file.size()),
                                          &width, &height, &channels, 4);
  if (pixels == nullptr) {
    return fail(Errc::InvalidArgument, "image \"{}\" could not be read: {}", path.generic_string(), stbi_failure_reason());
  }
  render::ImageData image{.width = static_cast<u32>(width), .height = static_cast<u32>(height)};
  image.rgba.resize(static_cast<usize>(width) * static_cast<usize>(height) * 4);
  std::memcpy(image.rgba.data(), pixels, image.rgba.size());
  stbi_image_free(pixels);
  return image;
}

render::ImageData halveImage(const render::ImageData& image) {
  if (image.width <= 1 && image.height <= 1) return image;
  render::ImageData out{.width = std::max(image.width / 2, 1u), .height = std::max(image.height / 2, 1u)};
  out.rgba.resize(usize{out.width} * out.height * 4);
  for (u32 y = 0; y < out.height; ++y) {
    const u32 y0 = std::min(y * 2, image.height - 1);
    const u32 y1 = std::min(y * 2 + 1, image.height - 1);
    for (u32 x = 0; x < out.width; ++x) {
      const u32 x0 = std::min(x * 2, image.width - 1);
      const u32 x1 = std::min(x * 2 + 1, image.width - 1);
      for (u32 c = 0; c < 4; ++c) {
        const auto at = [&](u32 px, u32 py) {
          return std::to_integer<u32>(image.rgba[(usize{py} * image.width + px) * 4 + c]);
        };
        const u32 sum = at(x0, y0) + at(x1, y0) + at(x0, y1) + at(x1, y1);
        out.rgba[(usize{y} * out.width + x) * 4 + c] = static_cast<std::byte>((sum + 2) / 4);
      }
    }
  }
  return out;
}

Result<ModelData> decodeGltf(std::span<const std::byte> file, const std::filesystem::path& path,
                             const GltfOptions& options) {
  const std::string name = path.generic_string();
  tinygltf::TinyGLTF loader;
  loader.SetImageLoader(&decodeImage, nullptr);
  tinygltf::Model gltf;
  std::string error;
  std::string warning;
  const std::string folder = path.parent_path().string();
  const auto* bytes = reinterpret_cast<const unsigned char*>(file.data());
  if (file.size() > std::numeric_limits<unsigned int>::max()) {
    return fail(Errc::InvalidArgument, "glTF \"{}\" is larger than 4 GiB", name);
  }
  const auto size = static_cast<unsigned int>(file.size());

  const bool binary = file.size() >= 4 && std::memcmp(file.data(), "glTF", 4) == 0;
  const bool ok = binary ? loader.LoadBinaryFromMemory(&gltf, &error, &warning, bytes, size, folder)
                         : loader.LoadASCIIFromString(&gltf, &error, &warning, reinterpret_cast<const char*>(bytes),
                                                      size, folder);
  if (!warning.empty()) log::warn(Category::Engine, "glTF \"{}\": {}", name, warning);
  if (!ok) {
    while (!error.empty() && (error.back() == '\n' || error.back() == ' ')) error.pop_back();
    // A buffer or image file that is not there is an I/O problem, not bad glTF.
    const bool missingFile = error.find("File not found") != std::string::npos ||
                             error.find("Failed to load external") != std::string::npos;
    return fail(missingFile ? Errc::IoFailure : Errc::InvalidArgument, "glTF \"{}\" could not be read: {}", name,
                error.empty() ? "unknown error" : error);
  }
  if (!gltf.extensionsRequired.empty()) {
    std::string list;
    for (const std::string& extension : gltf.extensionsRequired) list += (list.empty() ? "" : ", ") + extension;
    return fail(Errc::Unsupported, "glTF \"{}\" requires extensions this engine does not have: {}", name, list);
  }

  auto model = Decoder(gltf, name, options).run();
  if (!model) return model;
  usize triangles = 0;
  for (const ModelData::Primitive& p : model->primitives) triangles += p.mesh.indices.size() / 3;
  log::debug(Category::Engine, "glTF \"{}\": {} primitive(s), {} draw(s), {} triangles, {} image(s), {} material(s)",
             name, model->primitives.size(), model->draws.size(), triangles, model->images.size(),
             model->materials.size() - 1);
  return model;
}

// --- Model (main thread) ----------------------------------------------------------

Model::Model(Model&& other) noexcept
    : renderer_(std::exchange(other.renderer_, nullptr)),
      meshes_(std::move(other.meshes_)),
      textures_(std::move(other.textures_)),
      materials_(std::move(other.materials_)),
      draws_(std::move(other.draws_)),
      skeleton_(std::move(other.skeleton_)),
      skins_(std::move(other.skins_)),
      animations_(std::move(other.animations_)),
      bounds_(other.bounds_) {}

Model& Model::operator=(Model&& other) noexcept {
  if (this != &other) {
    release();
    renderer_ = std::exchange(other.renderer_, nullptr);
    meshes_ = std::move(other.meshes_);
    textures_ = std::move(other.textures_);
    materials_ = std::move(other.materials_);
    draws_ = std::move(other.draws_);
    skeleton_ = std::move(other.skeleton_);
    skins_ = std::move(other.skins_);
    animations_ = std::move(other.animations_);
    bounds_ = other.bounds_;
  }
  return *this;
}

Model::~Model() { release(); }

void Model::release() noexcept {
  if (renderer_ == nullptr) return;
  for (const render::MeshHandle mesh : meshes_) renderer_->destroyMesh(mesh);
  for (const render::TextureHandle texture : textures_) renderer_->destroyTexture(texture);
  meshes_.clear();
  textures_.clear();
  renderer_ = nullptr;
}

const AnimationClip* Model::animation(std::string_view name) const noexcept {
  for (const AnimationClip& clip : animations_) {
    if (clip.name == name) return &clip;
  }
  return nullptr;
}

void Model::extract(const glm::mat4& transform, render::FrameData& frame, const Pose* pose) const {
  const bool posed = pose != nullptr && pose->size() == skeleton_.size();
  const bool needNodes = posed || skinned();
  if (needNodes) modelTransforms(skeleton_, posed ? *pose : skeleton_.rest, scratch_);
  // Each skin's palette once: joint (as posed) * inverse bind.
  std::vector<u32> firstJoint(skins_.size(), render::kNotSkinned);
  for (usize s = 0; s < skins_.size(); ++s) {
    firstJoint[s] = static_cast<u32>(frame.joints.size());
    const ModelData::SkinData& skin = skins_[s];
    for (usize j = 0; j < skin.joints.size(); ++j) frame.joints.push_back(scratch_[skin.joints[j]] * skin.inverseBind[j]);
  }
  for (const Draw& draw : draws_) {
    render::MeshInstance instance{.mesh = draw.mesh, .material = materials_[draw.material]};
    if (draw.skin >= 0) {
      instance.transform = transform;
      instance.firstJoint = firstJoint[static_cast<usize>(draw.skin)];
    } else {
      instance.transform = transform * (posed ? scratch_[draw.node] : draw.transform);
    }
    frame.meshes.push_back(instance);
  }
}

Result<Model> uploadModel(render::Renderer& renderer, ModelData&& data, std::string_view name) {
  Model model;  // on any early return, its destructor destroys what was already made
  model.renderer_ = &renderer;
  model.bounds_ = data.bounds;

  // One texture per (image, usage): the same image as base colour (sRGB)
  // and as data would need two. Made on first use; unused images are skipped.
  std::map<std::pair<i32, render::TextureUsage>, render::TextureHandle> made;
  const auto texture = [&](i32 image, render::TextureUsage usage) -> Result<render::TextureHandle> {
    if (image < 0) return render::TextureHandle{};  // none: the renderer's default
    if (const auto it = made.find({image, usage}); it != made.end()) return it->second;
    auto handle = renderer.createTexture(data.images[static_cast<usize>(image)], usage,
                                         std::format("{} image {}", name, image));
    if (!handle) return tl::unexpected(std::move(handle.error()));
    model.textures_.push_back(*handle);
    made.emplace(std::pair{image, usage}, *handle);
    return *handle;
  };

  for (const ModelData::MaterialData& m : data.materials) {
    auto baseColour = texture(m.baseColourImage, render::TextureUsage::Colour);
    if (!baseColour) return tl::unexpected(std::move(baseColour.error()));
    auto normal = texture(m.normalImage, render::TextureUsage::Data);
    if (!normal) return tl::unexpected(std::move(normal.error()));
    auto metallicRoughness = texture(m.metallicRoughnessImage, render::TextureUsage::Data);
    if (!metallicRoughness) return tl::unexpected(std::move(metallicRoughness.error()));
    auto emissive = texture(m.emissiveImage, render::TextureUsage::Colour);
    if (!emissive) return tl::unexpected(std::move(emissive.error()));
    model.materials_.push_back({.baseColourFactor = m.baseColourFactor,
                                .metallicFactor = m.metallicFactor,
                                .roughnessFactor = m.roughnessFactor,
                                .normalScale = m.normalScale,
                                .doubleSided = m.doubleSided,
                                .emissiveFactor = m.emissiveFactor,
                                .baseColour = *baseColour,
                                .normal = *normal,
                                .metallicRoughness = *metallicRoughness,
                                .emissive = *emissive});
  }

  for (const ModelData::Primitive& primitive : data.primitives) {
    auto mesh = renderer.createMesh(primitive.mesh, std::format("{} {}", name, primitive.name));
    if (!mesh) return tl::unexpected(std::move(mesh.error()));
    model.meshes_.push_back(*mesh);
  }
  for (const ModelData::Draw& draw : data.draws) {
    model.draws_.push_back({.mesh = model.meshes_[draw.primitive],
                            .material = data.primitives[draw.primitive].material,
                            .transform = draw.transform,
                            .node = draw.node,
                            .skin = draw.skin});
  }
  model.skeleton_ = std::move(data.skeleton);
  model.skins_ = std::move(data.skins);
  model.animations_ = std::move(data.animations);
  log::info(Category::Engine, "model \"{}\" uploaded: {} mesh(es), {} texture(s), {} draw(s)", name,
            model.meshes_.size(), model.textures_.size(), model.draws_.size());
  return model;
}

AssetLoader<Model, ModelData> gltfLoader(render::Renderer& renderer, GltfOptions options) {
  return {
      .decode = [options](std::span<const std::byte> file, const std::filesystem::path& path) {
        return decodeGltf(file, path, options);
      },
      .finalize = [&renderer](ModelData&& data, const std::filesystem::path& path) {
        return uploadModel(renderer, std::move(data), path.filename().generic_string());
      },
  };
}

}  // namespace playground::engine

#pragma once
// =============================================================================
//  render/src/VulkanRenderer.h — the Vulkan renderer's class (internal).
//
//  Private to the render layer: other code uses createVulkanRenderer() and
//  sees only render::Renderer. The tests include this header to look inside
//  (swapchain size, frame counts).
//
//  OWNERSHIP AND DESTRUCTION ORDER
//    Members are declared in the order they are created, and C++ destroys
//    them in reverse: per-frame objects, then the command pool, pipeline,
//    swapchain, and last the gpu::Context (device, surface, instance). Every
//    object must die before the device it was made from, so the Context is
//    declared first. The destructor waits for the GPU to go idle before any
//    of that happens.
// =============================================================================

#include "playground/gpu/Buffer.h"
#include "playground/gpu/Context.h"
#include "playground/gpu/DeviceHandle.h"
#include "playground/gpu/Image.h"
#include "playground/gpu/Sampler.h"
#include "playground/gpu/Swapchain.h"
#include "playground/render/Resources.h"
#include "playground/render/VulkanRenderer.h"

#include "IblBaker.h"
#include "Mesh.h"
#include "PostProcess.h"
#include "ResourcePool.h"
#include "ShadowMap.h"
#include "UiOverlay.h"

#include <array>
#include <memory>
#include <optional>
#include <vector>

namespace playground::render {

// How many frames the CPU may be ahead of the GPU. Two lets the CPU record
// frame N+1 while the GPU draws frame N; more adds latency for little gain.
inline constexpr u32 kFramesInFlight = 2;

// Sprite buffers start with room for this many and double when outgrown.
inline constexpr u32 kInitialSpriteCapacity = 1024;
// A hard ceiling, so a runaway spawn fails with a clear message instead of
// asking the driver for gigabytes: 4M sprites x 48 bytes = 192 MiB per frame.
inline constexpr u32 kMaxSprites = 1u << 22;

// Mesh draw lists start with room for this many draws and double when outgrown.
inline constexpr u32 kInitialMeshDrawCapacity = 256;
inline constexpr u32 kMaxMeshDraws = 1u << 20;
inline constexpr u32 kInitialJointCapacity = 256;  // joint matrices: one character's skeleton is ~25-70
inline constexpr u32 kMaxJoints = 1u << 18;
inline constexpr u32 kMaxMeshes = 1u << 16;
// Particles and HUD rectangles: buffers start this size and double; hard ceilings as for sprites.
inline constexpr u32 kInitialParticleCapacity = 1024;
inline constexpr u32 kMaxParticles = 1u << 20;
inline constexpr u32 kInitialOverlayCapacity = 1024;
inline constexpr u32 kMaxOverlayRects = 1u << 18;
// Size of the bindless texture array (descriptor set 1). Vulkan guarantees
// at least 500,000 update-after-bind samplers per stage on any GPU with
// descriptor indexing, so this is far inside every limit.
inline constexpr u32 kMaxTextures = 4096;
// The first slots of the array hold the defaults a material falls back to.
inline constexpr u32 kWhiteTexture = 0;       // base colour and metallic-roughness: factors apply unchanged
inline constexpr u32 kFlatNormalTexture = 1;  // normal map: (0.5, 0.5, 1) = straight out of the surface
inline constexpr u32 kDefaultTextureCount = 2;
// The split-sum BRDF table (BrdfLut.h): its size, and samples per entry.
inline constexpr u32 kBrdfLutSize = 64;
inline constexpr u32 kBrdfLutSamples = 128;

// One frame copied back to the CPU (requestCapture / takeCapture): for pixel
// tests and screenshots. Always RGBA, 8 bits per channel, top row first.
struct CapturedFrame {
  u32 width = 0;
  u32 height = 0;
  std::vector<u8> rgba;  // width * height * 4

  struct Pixel {
    u8 r, g, b, a;
  };
  [[nodiscard]] Pixel at(u32 x, u32 y) const noexcept {
    const usize i = (static_cast<usize>(y) * width + x) * 4;
    return {rgba[i], rgba[i + 1], rgba[i + 2], rgba[i + 3]};
  }
};

class VulkanRenderer final : public Renderer {
 public:
  [[nodiscard]] static Result<std::unique_ptr<VulkanRenderer>> create(platform::Platform& platform,
                                                                      platform::Window& window,
                                                                      const VulkanRendererDesc& desc);
  ~VulkanRenderer() override;

  [[nodiscard]] std::string_view name() const noexcept override { return "vulkan"; }
  [[nodiscard]] Status onFramebufferResized(platform::Extent2D size) override;
  [[nodiscard]] Status renderFrame(const FrameTime& time, const FrameData& frame) override;

  [[nodiscard]] Result<MeshHandle> createMesh(const MeshData& mesh, std::string_view debugName) override;
  [[nodiscard]] Result<TextureHandle> createTexture(const ImageData& image, TextureUsage usage,
                                                    std::string_view debugName) override;
  void destroyMesh(MeshHandle mesh) noexcept override;
  void destroyTexture(TextureHandle texture) noexcept override;
  [[nodiscard]] Status setEnvironment(const ProceduralSky& sky, const EnvironmentQuality& quality) override;
  [[nodiscard]] Status setEnvironment(const HdrImage& panorama, const EnvironmentQuality& quality) override;
  [[nodiscard]] Status enableUi() override;
  void disableUi() noexcept override;
  [[nodiscard]] bool integratedGpu() const noexcept override {
    return context_.physicalDevice().type == VK_PHYSICAL_DEVICE_TYPE_INTEGRATED_GPU;
  }
  [[nodiscard]] FrameStats lastFrameStats() const noexcept override {
    return {.drawCalls = lastDrawCalls_ + (lastUiDrawLists_ > 0 ? 1u : 0u), .meshDraws = lastMeshDraws_,
            .sprites = lastSpriteCount_, .uiDrawLists = lastUiDrawLists_};
  }
  [[nodiscard]] bool uiEnabled() const noexcept { return ui_ != nullptr; }

  // For tests and diagnostics.
  [[nodiscard]] const gpu::Context& context() const noexcept { return context_; }
  [[nodiscard]] const gpu::Swapchain& swapchain() const noexcept { return *swapchain_; }
  [[nodiscard]] u64 framesPresented() const noexcept { return framesPresented_; }
  [[nodiscard]] u32 swapchainRecreations() const noexcept { return recreations_; }
  // Room in the largest per-frame sprite buffer, in sprites.
  [[nodiscard]] u32 spriteCapacity() const noexcept;
  [[nodiscard]] u32 lastSpriteCount() const noexcept { return lastSpriteCount_; }
  [[nodiscard]] u32 lastDrawCalls() const noexcept { return lastDrawCalls_; }
  [[nodiscard]] const gpu::Image& depthBuffer() const noexcept { return depth_; }
  [[nodiscard]] u32 lastMeshDrawCount() const noexcept { return lastMeshDraws_; }
  [[nodiscard]] const EnvironmentMaps& environment() const noexcept { return environment_; }
  [[nodiscard]] u32 environmentBakes() const noexcept { return environmentBakes_; }
  [[nodiscard]] const PostProcess& post() const noexcept { return *post_; }
  [[nodiscard]] const ShadowMap& shadowMap() const noexcept { return *shadowMap_; }
  // Did the last frame go through the HDR target (meshes or sky), or straight
  // to the swapchain (sprites only)? How many meshes went into the shadow map?
  [[nodiscard]] bool lastFrameUsedHdr() const noexcept { return lastFrameUsedHdr_; }
  [[nodiscard]] u32 lastShadowCasters() const noexcept { return lastShadowCasters_; }
  // World -> shadow map (cascade 0), as used by the last frame with shadows,
  // and all of that frame's cascades with their split depths.
  [[nodiscard]] const glm::mat4& lastLightViewProjection() const noexcept { return lastCascades_.cascades[0].viewProjection; }
  [[nodiscard]] const CascadedShadows& lastCascades() const noexcept { return lastCascades_; }
  // Shadow-caster draws per cascade in the last frame (after culling to each cascade's map).
  [[nodiscard]] const std::array<u32, kMaxShadowCascades>& lastCascadeCasterDraws() const noexcept {
    return lastCascadeCasterDraws_;
  }
  [[nodiscard]] u32 lastPointLightCount() const noexcept { return lastPointLights_; }
  // Meshes left out of the last scene pass for lying outside the camera's view.
  [[nodiscard]] u32 lastViewCulled() const noexcept { return lastViewCulled_; }
  [[nodiscard]] u32 lastParticleCount() const noexcept { return lastParticles_; }
  [[nodiscard]] u32 lastOverlayRectCount() const noexcept { return lastOverlayRects_; }
  // Live resources (textures: not counting the built-in defaults), and those
  // destroyed but waiting for in-flight frames to finish.
  [[nodiscard]] usize meshCount() const noexcept { return meshes_.liveCount(); }
  [[nodiscard]] usize textureCount() const noexcept { return textures_.liveCount() - kDefaultTextureCount; }
  [[nodiscard]] usize retiredResourceCount() const noexcept {
    return meshes_.retiredCount() + textures_.retiredCount();
  }

  // Copies the next rendered frame back to the CPU; takeCapture() waits for
  // the GPU and returns it. Errc::Unsupported if this window's swapchain
  // cannot be copied from; Errc::InvalidState if no frame was captured.
  void requestCapture() noexcept { captureRequested_ = true; }
  [[nodiscard]] Result<CapturedFrame> takeCapture();

 private:
  // The objects one frame in flight needs. The command buffer is freed with
  // the command pool, so it is a plain handle.
  // One mesh draw, as recorded: which buffers to bind. The draw's data
  // (transform, material) is entry i of the frame's meshDraws buffer.
  struct MeshCommand {
    VkBuffer vertices = VK_NULL_HANDLE;
    VkBuffer indices = VK_NULL_HANDLE;
    u32 indexCount = 0;
    bool castsShadow = true;
    Aabb bounds;          // world space: for culling against each shadow cascade
    u32 cascadeMask = 0;  // bit i: draw into shadow cascade i (writeFrameUniforms)
    bool inView = true;   // inside the camera's view (writeFrameUniforms): else not drawn there
  };

  struct Frame {
    VkCommandBuffer commandBuffer = VK_NULL_HANDLE;
    gpu::Semaphore imageAcquired;  // signalled when the swapchain image is ours to draw in
    gpu::Fence inFlight;           // signalled when the GPU has finished this frame
    gpu::Buffer sprites;           // this frame's sprite data, persistently mapped
    u32 opaqueCount = 0;           // sprites [0, opaqueCount) are opaque...
    u32 blendedCount = 0;          // ...the next blendedCount are translucent, back to front
    gpu::Buffer meshDraws;         // this frame's MeshDrawGpu[], persistently mapped
    gpu::Buffer joints;            // this frame's joint palettes (FrameData::joints), mat4[], found by address
    std::vector<MeshCommand> meshCommands;  // one per entry of meshDraws, in order
    u32 singleSidedCount = 0;      // meshCommands [0, n) are culled; the rest are double-sided...
    u32 glowStart = 0;             // ...up to here; from here on, MeshInstance::glow (added, no depth)
    bool drawSky = false;          // FrameData::drawSky, for recording
    bool drawUi = false;           // FrameData::drawUi (and the overlay exists)
    bool useHdr = false;           // meshes or sky this frame: scene -> HDR -> composite; else sprites only
    bool drawShadows = false;      // render the shadow map this frame
    u32 cascades = 1;              // how many shadow cascades (layers) to render
    ShadowSettings shadows;        // its bias settings
    BloomSettings bloom;
    DepthOfFieldSettings depthOfField;
    f32 renderScale = 1.0f;        // FrameData::renderScale, clamped
    gpu::Buffer pointLights;       // PointLightGpu[kMaxPointLights] (set 0, binding 1), persistently mapped
    gpu::Buffer particles;         // ParticleGpu[], persistently mapped, found by address
    u32 particleCount = 0;
    gpu::Buffer overlay;           // OverlayRectGpu[], persistently mapped, found by address
    u32 overlayCount = 0;
    f32 exposure = 1.0f;
    ToneMap toneMap = ToneMap::None;
    gpu::Buffer uniforms;          // this frame's FrameUniforms (camera, lights), persistently mapped
    VkDescriptorSet descriptorSet = VK_NULL_HANDLE;  // points the shader at `uniforms`; freed with the pool
    gpu::Buffer capture;           // a copy of the frame for takeCapture(), when requested
    bool recordCapture = false;    // copy THIS submission's image into `capture`
    bool hasCapture = false;       // `capture` holds the newest finished capture (kept when the slot is reused)
    VkExtent2D captureExtent{};
    VkFormat captureFormat = VK_FORMAT_UNDEFINED;
  };

  VulkanRenderer(platform::Window& window, gpu::Context context, const VulkanRendererDesc& desc);

  [[nodiscard]] Status createDescriptorLayouts();
  [[nodiscard]] Status createPostAndShadows();
  [[nodiscard]] Status createTextureResources();
  [[nodiscard]] Status createSwapchain(platform::Extent2D size);
  [[nodiscard]] Status createDepthBuffer(VkExtent2D extent);
  [[nodiscard]] Status writeFrameUniforms(Frame& frame, const FrameData& frameData);
  [[nodiscard]] Status prepareCapture(Frame& frame);
  [[nodiscard]] Status createPipeline(VkFormat colourFormat);
  [[nodiscard]] Status createFrameResources();
  [[nodiscard]] Status writeSprites(Frame& frame, const FrameData& frameData);
  [[nodiscard]] Status writeMeshes(Frame& frame, const FrameData& frameData);
  [[nodiscard]] static Status checkLimits(const FrameData& frameData);
  [[nodiscard]] Status writePointLights(Frame& frame, const FrameData& frameData);
  [[nodiscard]] Status writeParticles(Frame& frame, const FrameData& frameData);
  [[nodiscard]] Status writeOverlay(Frame& frame, const FrameData& frameData);
  // Grows `buffer` (doubling from `initialCount`) until it holds `count`
  // elements of `elementBytes`. The frame's fence says the GPU is done with it.
  [[nodiscard]] Status ensureCapacity(gpu::Buffer& buffer, u64 count, u64 elementBytes, u64 initialCount,
                                      const char* name);
  [[nodiscard]] Result<TextureHandle> addTexture(gpu::Image image, std::string_view debugName);
  [[nodiscard]] Status installEnvironment(Result<EnvironmentMaps> maps);
  void writeEnvironmentBinding(u32 binding, VkImageView view) const noexcept;
  void writeSetOneBinding(u32 binding, VkImageView view, VkSampler sampler, VkImageLayout layout) const noexcept;
  [[nodiscard]] u32 textureSlot(TextureHandle texture, u32 fallback) noexcept;
  [[nodiscard]] Status recordCommands(const Frame& frame, u32 imageIndex) const;

  platform::Window& window_;
  VulkanRendererDesc desc_;

  // Creation order; destruction is the reverse. Do not reorder.
  gpu::Context context_;
  std::optional<gpu::Swapchain> swapchain_;
  gpu::Image depth_;                            // one depth buffer, rebuilt with the swapchain
  std::vector<gpu::Semaphore> renderFinished_;  // one per swapchain IMAGE, not per frame (see .cpp)
  gpu::DescriptorSetLayout frameSetLayout_;     // set 0: the per-frame uniform buffer
  gpu::DescriptorSetLayout textureSetLayout_;   // set 1: every texture (bindless array)
  gpu::PipelineLayout pipelineLayout_;          // shared by the scene pipelines: sets 0 and 1, an address and a cascade
  gpu::PipelineLayout overlayLayout_;           // the HUD: no sets, an address and the screen size
  gpu::Pipeline meshPipeline_;     // lit, textured meshes: back faces culled, depth test + write
  gpu::Pipeline doubleSidedPipeline_;  // the same, no culling (Material::doubleSided)
  gpu::Pipeline glowPipeline_;         // the same, no culling, no depth write, added (MeshInstance::glow)
  gpu::Pipeline skyPipeline_;          // the environment behind everything: far plane, no depth writes
  gpu::Pipeline opaquePipeline_;   // sprites: depth test + depth write
  gpu::Pipeline blendedPipeline_;  // sprites: depth test, NO depth write (translucent, sorted back to front)
  gpu::Pipeline particlePipeline_; // particles into the HDR target: depth test, no depth write, premultiplied blend
  gpu::Pipeline particleDepthPipeline_;  // the same, writing only view depth (alpha), nearest wins
  gpu::Pipeline overlayPipeline_;  // the HUD onto the swapchain: no depth test, alpha blend
  VkFormat pipelineFormat_ = VK_FORMAT_UNDEFINED;
  gpu::CommandPool commandPool_;
  gpu::DescriptorPool descriptorPool_;
  std::array<Frame, kFramesInFlight> frames_{};
  gpu::Sampler sampler_;                        // one for every texture: trilinear, repeat, anisotropic
  gpu::DescriptorPool textureDescriptorPool_;   // update-after-bind: textures are added while frames are in flight
  VkDescriptorSet textureSet_ = VK_NULL_HANDLE;  // freed with its pool
  // Image-based lighting: the baker, its maps, and the BRDF table (set 1, bindings 1-4).
  std::optional<IblBaker> baker_;
  // The HDR scene target, bloom and composite; the sun's shadow map (set 1, binding 5).
  std::optional<PostProcess> post_;
  std::optional<ShadowMap> shadowMap_;
  std::array<f32, 4> swapchainClear_{};  // desc_.clearColour, sRGB-encoded for a _UNORM swapchain
  EnvironmentMaps environment_;
  gpu::Image brdfLut_;
  u32 environmentBakes_ = 0;
  // Declared last: destroyed first, while the device still exists.
  ResourcePool<gpu::Image, TextureHandle> textures_{kMaxTextures, "texture"};
  ResourcePool<Mesh, MeshHandle> meshes_{kMaxMeshes, "mesh"};
  // The developer UI (enableUi), last of all: destroyed first, its pipeline
  // and descriptor pool going while the device is still there.
  std::unique_ptr<UiOverlay> ui_;

  u32 frameIndex_ = 0;          // which Frame slot is next
  u64 framesPresented_ = 0;
  u32 recreations_ = 0;
  bool swapchainOutOfDate_ = false;
  u32 lastSpriteCount_ = 0;
  u32 lastDrawCalls_ = 0;
  u32 lastMeshDraws_ = 0;
  u32 lastUiDrawLists_ = 0;
  bool lastFrameUsedHdr_ = false;
  u32 lastShadowCasters_ = 0;
  Aabb lastSceneBounds_;  // every mesh drawn this frame, world space (for framing the shadow map)
  CascadedShadows lastCascades_;
  std::array<u32, kMaxShadowCascades> lastCascadeCasterDraws_{};
  u32 lastViewCulled_ = 0;  // meshes left out of the last scene pass (outside the view)
  u32 lastPointLights_ = 0;
  u32 lastParticles_ = 0;
  u32 lastOverlayRects_ = 0;
  bool captureRequested_ = false;
  std::vector<u32> blendedOrder_;  // scratch for sorting translucent sprites; reused every frame
};

}  // namespace playground::render

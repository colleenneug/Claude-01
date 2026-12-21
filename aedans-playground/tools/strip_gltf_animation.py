#!/usr/bin/env python3
"""Keep only the animation of a binary glTF (.glb): nodes and clips, no mesh.

Meshy hands out each animation of a rigged character as a whole .glb: the
skeleton, the animation, and a full copy of the mesh and its textures. The
game only needs the motion from those (CharacterModels.h): the body comes
from body.glb. This writes a .glb with the node tree and the animations
only, a few hundred KB instead of many MB, so clip files load fast and take
no GPU memory.

    python3 tools/strip_gltf_animation.py walking.glb walk.glb [--name walk]

--name renames the (first) animation. Standard library only.
"""

import argparse
import json
import struct
import sys

GLB_MAGIC = 0x46546C67  # "glTF"
CHUNK_JSON = 0x4E4F534A
CHUNK_BIN = 0x004E4942


def read_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, version, length = struct.unpack_from("<III", data, 0)
    if magic != GLB_MAGIC or version != 2:
        sys.exit(f"{path}: not a glTF 2.0 binary (.glb)")
    offset = 12
    doc, binary = None, b""
    while offset < min(length, len(data)):
        chunk_length, chunk_type = struct.unpack_from("<II", data, offset)
        chunk = data[offset + 8: offset + 8 + chunk_length]
        if chunk_type == CHUNK_JSON:
            doc = json.loads(chunk.decode("utf-8"))
        elif chunk_type == CHUNK_BIN and not binary:
            binary = chunk
        offset += 8 + chunk_length
    if doc is None:
        sys.exit(f"{path}: no JSON chunk")
    return doc, binary


def pad4(data, fill):
    return data + fill * ((4 - len(data) % 4) % 4)


def write_glb(path, doc, binary):
    text = pad4(json.dumps(doc, separators=(",", ":")).encode("utf-8"), b" ")
    binary = pad4(binary, b"\0")
    chunks = struct.pack("<II", len(text), CHUNK_JSON) + text
    if binary:
        chunks += struct.pack("<II", len(binary), CHUNK_BIN) + binary
    with open(path, "wb") as f:
        f.write(struct.pack("<III", GLB_MAGIC, 2, 12 + len(chunks)) + chunks)


def strip(doc, binary, name=None):
    animations = doc.get("animations", [])
    if not animations:
        sys.exit("the file has no animation to keep")

    # The accessors the animations read, copied into a new buffer in order.
    used = sorted({s[key] for a in animations for s in a.get("samplers", []) for key in ("input", "output")})
    new_index = {}
    accessors, views, out = [], [], bytearray()
    for old in used:
        accessor = dict(doc["accessors"][old])
        if "sparse" in accessor:
            sys.exit("sparse accessors are not supported")
        view = doc["bufferViews"][accessor["bufferView"]]
        if view.get("buffer", 0) != 0:
            sys.exit("only the .glb's own buffer is supported")
        components = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[accessor["type"]]
        size = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}[accessor["componentType"]] * components
        stride = view.get("byteStride", size)
        start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        packed = b"".join(binary[start + i * stride: start + i * stride + size] for i in range(accessor["count"]))
        while len(out) % 4:
            out.append(0)
        views.append({"buffer": 0, "byteOffset": len(out), "byteLength": len(packed)})
        out += packed
        accessor["bufferView"] = len(views) - 1
        accessor.pop("byteOffset", None)
        new_index[old] = len(accessors)
        accessors.append(accessor)

    for a in animations:
        for s in a.get("samplers", []):
            s["input"] = new_index[s["input"]]
            s["output"] = new_index[s["output"]]
    if name:
        animations[0]["name"] = name

    # Nodes keep their names, tree and rest transforms; meshes, skins and
    # cameras go.
    nodes = []
    for node in doc.get("nodes", []):
        node = {k: v for k, v in node.items() if k not in ("mesh", "skin", "camera", "weights")}
        nodes.append(node)

    stripped = {
        "asset": {"version": "2.0", "generator": "Aedan's Playground strip_gltf_animation.py"},
        "nodes": nodes,
        "animations": animations,
        "accessors": accessors,
        "bufferViews": views,
        "buffers": [{"byteLength": len(out)}],
    }
    if "scenes" in doc:
        stripped["scenes"] = doc["scenes"]
        stripped["scene"] = doc.get("scene", 0)
    return stripped, bytes(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", help="the .glb with an animation (and a mesh)")
    parser.add_argument("target", help="where to write the animation-only .glb")
    parser.add_argument("--name", help="rename the animation")
    args = parser.parse_args()
    doc, binary = read_glb(args.source)
    stripped, out = strip(doc, binary, args.name)
    write_glb(args.target, stripped, out)
    channels = sum(len(a.get("channels", [])) for a in stripped["animations"])
    print(f"{args.target}: {len(stripped['nodes'])} nodes, {len(stripped['animations'])} animation(s), "
          f"{channels} channels, {12 + 8 + len(out)} bytes of data")


if __name__ == "__main__":
    main()

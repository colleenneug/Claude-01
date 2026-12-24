# Aedan's Playground — Complete Master Handoff

The whole engine from the first commit to now, plus a readiness audit for
hosting **Erebus Cradle**. To resume, paste this file into a new session. The
long-term plan is in `ROADMAP.md`; how to build, run and troubleshoot is in
`README.md`.

- **What it is:** a C++20 / Vulkan 1.3 engine built from scratch. It exists
  to learn engine architecture, memory management and data-oriented design,
  and to host **Erebus Cradle**, the OpenGL 4.1 game in `../cpp/` (about
  22,500 lines, with 36 missions and 125 weapons in `../cpp/content`).
- **Where:** repository `colleenneug/Claude-01`, folder `aedans-playground/`,
  branch `claude/scifi-game-classes-c2ljc6` (it holds everything on
  `claude/relaxed-cray-5kc2fl` plus the rest of the port, below). There are 51 commits, from `d065ae6`
  (2026-11-15) to this one. No pull request is open.

**Latest: skeletal animation and character models** (graphics step "Meshy
characters", steps 1 and 2 of 3). The engine now draws skinned glTF models:
`engine/Animation.h` (skeletons, clips, sampling, crossfading `Animator`,
clips bound by node name so each animation can come from its own file),
skins and clips read by `engine/Gltf.cpp`, GPU skinning in `pbr.vert` and
`shadow.vert` (each vertex's four joints read by buffer address:
`render::SkinVertex`, `FrameData::joints`, `MeshInstance::firstJoint`; no
new pipelines). `app/CharacterModels.h` draws players ("strider"), crew and
Cybers as models wherever `assets/models/characters/<id>/body.glb` exists,
and as boxes otherwise; LOW graphics caps their textures at 1024 px
(`GltfOptions::maxTextureSize`). `--model` previews play a model's first
animation. `tools/strip_gltf_animation.py` cuts Meshy's per-animation
files down to the motion. New suite `animation_tests` (CC-BY Khronos
sample in `tests/assets`), and a GPU skinning case in `mesh_tests`. Step 3,
the first Meshy-made Strider, waits for a working Meshy API key.

 (branch
`claude/scifi-game-classes-c2ljc6`, `66df5f0` … this commit). On top of
Part 3 stage 1 below: **space** (`SpaceFlight`, `SpaceScene`), **the Cradle**
(`Stations.cpp`) and docking, landing and the airlock; **open-world planets**
(`OpenWorld.cpp`, mode = world); the **first ship** at the campaign's end;
**side missions** on the route; **the crew**: talk, bounty boards,
upgrades (applied to loadouts), the Rook's appraisal and black market, the
shipyard (`Posts.cpp`, `ErebusPosts.cpp`); **every sound** (`Sounds.cpp`,
all 73 effects and 5 loops, `ErebusAudio`); **the gun in your hands** with
each weapon's own look (`WeaponLooks.cpp`, `ViewModel.cpp`), aiming and
sniper scopes; **radar**, the **leave-mission** screen, **graphics quality**
(F9, `--quality`); and **online** (`Coop.cpp`, protocol 1007): copies of
places of up to 12, squads, friends, gamer tags (`Account.cpp`), the social
screen (F2), join friend, space with everyone's ships and drop beams, the
Pit and the Sump (PvP) and the Tuning, LAN discovery and auto-hosting
(`net/Discovery.cpp`, O on the slot screen or `--online`), several servers
(`--peer`, `--find-peers`: a full server sends players on), leaving online
missions, and lag compensation. New suites `erebus_space_tests`,
`erebus_posts_tests`, `erebus_online_tests` (including a whole-journey test:
HOME to space to a planet). How to play: `PLAYING_EREBUS.md`. Verified:
a clean rebuild (debug, 0 warnings) and `xvfb-run -a ctest --preset debug
-j1`, **50/50**. Not yet built with MSVC or run on a real GPU.

**Before that: the Erebus Cradle port, Part 3, stage 1**: every
campaign mission and side contract after HOME is playable. Expeditions
(rooms, doors, stages) and arenas (walls, cover, waves) are built from the
mission files; every stage kind (clear, reach, hold, uplink, collect,
destroy, champion, sequence, boss) works, with reinforcements, bosses,
the three field abilities (Q/E) and weapon drops; the HUD has the
objective's live line, a waypoint and a boss bar; co-op carries all of
it (wire version 1002). New suite `erebus_levels_tests`: a scripted
player finishes all 25 playable missions. Debug **47/47**
(`xvfb-run -a ctest --preset debug`), 0 warnings. The rest of Part 3 (Space, the
Cradle, the hub counters, radar, sounds, lag compensation, the final
clean-rebuild pass) was **stopped at the user's request**; see §5.

**Before that: the Erebus Cradle port, Part 2** (`b00efe4` … `25b057d`): the
whole game flow (`--scene erebus`), combat, records, the Kourou hideout and
hub, two-player co-op (`--server` / `--connect` with `--scene erebus`), and
the Damaged Helmet removed. Debug **46/46** (`xvfb-run -a ctest --preset
debug`, 367 s): 31 doctest suites with **396 test cases**, 0 warnings,
0 Vulkan validation errors or warnings, including the e2e tests
`erebus_coop_e2e` (a server and two bots clear Mission 1 together) and
`erebus_netgame_e2e` (the windowed game on a co-op server). Release
**46/46**; ASan+UBSan: the 9 Erebus tests (`-L erebus`) 9/9.

**Verified at earlier snapshots** (a clean rebuild of `7ea77ea`; `8d462fc`
changed only this file). The Erebus Cradle port, Part 1
(`2ec2da3` and the commit after it): debug, release and ASan+UBSan
**40/40** each, 28 doctest suites with **362 test cases**, 0 warnings,
0 Vulkan validation errors or warnings. **Before that:** Visual Parity steps 1 and 2
(procedural surfaces, fog; `d106dd4`) added 3 tests, and steps 3 and 4
(pixel-font HUD, point lights, 3 shadow cascades, depth of field,
particles; this commit) 2 more: debug **37/37** (26 doctest suites, 333
test cases), 0 warnings, 0 validation errors or warnings. gpu_tests once
failed to open the Xvfb display in a full run (Xvfb resets when its last
window closes); it then passed 3 out of 3 times on its own and in a second
full run.

| Check | Result |
|---|---|
| `xvfb-run -a ctest --preset debug` | **32/32 passed** (99 s) |
| Unit-test suites | **22** doctest suites, **277 test cases**, **143,560 checks** (assertions), 0 failed |
| End-to-end and smoke checks | **10** (real app under Xvfb, real X11 keys and mouse, multi-process server and bots) |
| Compiler warnings | **0** in a clean rebuild of all 268 build steps (warnings are errors) |
| Vulkan validation | **0 errors, 0 warnings**: the only validation lines are gpu_tests' deliberately injected ones |
| Other `[error]` log lines | 4, all deliberate: a wrong-version client, the fake renderer's simulated device loss, gpu_tests' injected message, and `app_no_display` |

**Size** (from `git ls-files`, excluding vendored code):

| Part | Lines |
|---|---|
| Engine C++ (11 libraries) | ~21,100 |
| GLSL shaders (18 files) | ~790 |
| CMake | ~900 |
| Tests: C++ | ~8,040 |
| Tests: e2e shell scripts | ~530 |
| Docs (`*.md`) | ~1,900 |
| Tools (`make_demo_assets.py`) | ~370 |

Per library (C++), at `8d462fc`: core 1,187 · platform 761 · gpu 2,745 ·
ecs 448 · render 4,062 (+787 GLSL) · engine 5,032 · net 954 · physics 947 ·
audio 655 · game 2,272 · app 2,017. After Visual Parity steps 1–4: render
5,486 (+1,451 GLSL in 25 files), engine 5,282, gpu 2,762, app 2,357, tests
9,866.

Vendored, not counted: Jolt Physics 5.3.0, Dear ImGui 1.91.9b, miniaudio
0.11.21, VMA 3.3.0, `tl::expected`.

**Working with the user**
- Standing guidelines:
  - modern C++20 (RAII, smart pointers, `std::span`, designated initialisers);
  - avoid over-engineering;
  - clean, commented, production-ready code;
  - strict error handling and logging.
- Each session starts with "read HANDOFF.md, run `xvfb-run -a ctest --preset
  debug`".
- The user may be young or new to this. Keep explanations short and plain.
- The user's milestone numbers (§3) differ from `ROADMAP.md`'s.
- **Every asset is generated** by `tools/make_demo_assets.py`, or is Erebus
  Cradle's own content (`../cpp/content`). The Khronos Damaged Helmet
  (CC BY-NC, non-commercial) was removed in Part 2; a generated trophy
  (`models/trophy.glb`) stands on its pedestal.

---

## 1. Complete Architecture Overview

Each folder is a static library with its own public `include/`. A library can
include only the ones below it, so a wrong `#include` is a build error.
Third-party code stays private to one library and never appears in a public
header:
- Vulkan and VMA: `gpu`, and `render`'s private sources;
- ENet: `net/src/Host.cpp`;
- Jolt: `physics/src/PhysicsWorld.cpp`;
- miniaudio: `audio/src/`;
- Dear ImGui: `render/src/UiOverlay.cpp` and `engine/src/{DebugUi,Editor,Hud}.cpp`;
- tinygltf, stb and nlohmann-json: `engine/src`;
- spdlog: `core/src`.

```
                    app   (scenes, --server, --connect, --headless)
                     │
                    game  (protocol v4, prediction, server, client)
                   /    \
            engine        net ──────────────┐
       /    |    \   \                      │
 render  physics  audio  ecs                │
    │                                       │
   gpu                                      │
    │                                       │
 platform                                   │
    │                                       │
   core ◄───────────────────────────────────┘   (everything sits on core)
```

| Library (target) | May use | Responsibilities | Key types |
|---|---|---|---|
| **core** | spdlog (private), threads | Errors as values (`Result<T>` = `tl::expected<T, Error>`). Categorised logging to console and file. Asserts (`PG_ASSERT`, `PG_VERIFY`). Frame clock. The **120 Hz fixed-step accumulator**: frames clamped to 0.25 s and at most 8 steps, plus interpolation alpha. **Job system** (thread pool, futures, counters, `parallelFor`). Ctrl+C / SIGTERM become a stop request. | `Result`, `Error`, `log::Session`, `FrameClock`, `FixedStepAccumulator`, `JobSystem`, `InterruptGuard` |
| **platform** | core, GLFW | GLFW lifetime and the window (resize, minimise, focus). Keyboard, mouse and wheel snapshots with press/release edges. A latch so each press reaches exactly one fixed step. Keys released on focus loss. Mouse and keys can be dropped for the UI. | `Platform`, `Window`, `InputCollector`, `InputState`, `InputLatch` |
| **gpu** | platform, Vulkan 1.3, VMA | Instance and validation (messages counted; any error fails). Surface, and GPU choice with every rejection logged. Device with dynamic rendering, sync2, timeline semaphores, bindless and buffer device address. Memory, buffers (staging, readback), images (2D, cube, mips by blit), samplers, swapchain. RAII on every handle. | `Context`, `Device`, `Allocator`, `Buffer`, `Image`, `Sampler`, `Swapchain`, `DeviceHandle<T>` |
| **ecs** | core | Sparse-set components, generational entity handles, multi-component views, deferred destruction, `entities()`, `clear()` | `World`, `Entity`, `ComponentPool<T>` |
| **render** | platform, glm; gpu and ImGui private | The `Renderer` interface and a Vulkan-free `FrameData`. The Vulkan renderer: 25k instanced sprites, bindless PBR meshes, GPU-baked IBL, skybox, sun shadow map, HDR, bloom, ACES/PBR Neutral tone mapping, sRGB-correct composite, the ImGui overlay, procedural surfaces (`MaterialType`), height/distance fog, generated meshes (box, sphere, terrain), frame capture for pixel tests. Resources sit behind generational handles and are freed late. | `Renderer`, `FrameData`, `MeshData`, `Material`, `MaterialType`, `FogSettings`, `MeshInstance`, `FrameStats`, `box`/`sphere`/`terrainPlane`; private: `VulkanRenderer`, `UiOverlay`, `IblBaker`, `ShadowMap`, `PostProcess` |
| **physics** (`engine_physics`) | core, ecs, glm; Jolt private | Bodies (box, sphere, capsule, mesh; static, kinematic or dynamic). `CharacterVirtual` characters (slopes, stairs, walls). Raycasts with layer masks. Contact events sorted by body id. A bridge running Jolt's jobs on our `JobSystem`. Deterministic across thread counts. | `PhysicsWorld`, `BodyDesc`, `ShapeDesc`, `CharacterDesc`, `RaycastHit`, `ContactEvent`, `Layer` |
| **audio** (`engine_audio`) | core, glm; miniaudio private | Clips, voices and a listener, with inverse-distance attenuation, panning and Doppler. Output to the sound device, else the null device (`PLAYGROUND_AUDIO=null`), or manual mixing for tests. `synth` makes the sounds procedurally. | `AudioEngine`, `Output`, `ClipId`, `VoiceId`, `PlayDesc`, `Listener`, `synth::*` |
| **engine** | render, ecs, physics, audio; tinygltf, stb, nlohmann-json, ImGui private | The application loop. Cameras (ortho/perspective, reverse-Z, picking) with an orbit/fly/walk controller. Async asset manager (glTF 2.0, HDR panoramas). Input actions. Components and systems. `PhysicsSystem` and `audioSystem`. Developer UI, editor, profiler, JSON scene files. Cutscenes and the HUD. | `Application`, `Camera`, `CameraController`, `AssetManager`, `ActionMap`, `Transform3D`, `RigidBody`, `CharacterController`, `PhysicsSystem`, `AudioSource`, `DebugUi`, `Editor`, `SceneSerializer`, `CutsceneSequence`, `CutscenePlayer`, `hud::*` |
| **net** (`engine_net`) | core, glm; ENet private | UDP hosts with reliable-ordered and unreliable channels. **Simulated latency, jitter and loss.** Endian-safe, overrun-proof bit packing. Quantization (bounded floats, smallest-three quaternions). | `Host`, `Peer`, `Packet`, `NetworkConditions`, `BitWriter`, `BitReader` |
| **game** | engine, net | The networked game, with no window or GPU. **Protocol v4**: Hello, Welcome, Reject, Spawn, Despawn, Input, Snapshot (full or delta), CutsceneStart, CutsceneEnd. One shared movement rule. A rate-limited input queue. Prediction and interpolation. The authoritative server and the client. `BasicPrediction<State,Input>` and `BasicInputQueue<Input,Burst,MaxQueued>` serve both games. **Erebus Cradle** (`erebus/`): content, records, campaign rules, sites, movement, combat and hostiles, `MissionWorld` (one world, several players), cutscenes, the mission bot, and co-op (`CoopProtocol`, `CoopServer`, `CoopClient`). | `protocol::*`, `stepPlayer`, `InputQueue`, `Prediction`, `SnapshotBuffer`, `InterpolationClock`, `GameServer`, `GameClient`; `erebus::Content`, `Profile`, `ProfileStore`, `Campaign`, `Site`, `PlayerMotor`, `Weapon`, `Hostile`, `MissionWorld`, `MissionBot`, `CoopServer`, `CoopClient` |
| **app** | engine, game | The program: start-up order and command-line options. The 3D physics scene (`ModelScene`, the default), the 2D sprite scene (`SpriteScene`), the procedural surfaces scene (`SurfaceScene`), the network client (`NetScene`), Erebus Cradle's mission (`MissionScene`) and whole game (`ErebusGame`), and the headless servers and bots (`Server.cpp`). | `Scene`, `ModelScene`, `SpriteScene`, `SurfaceScene`, `NetScene`, `MissionScene`, `ErebusGame`, `runServer`, `runClient`, `runErebusServer`, `runErebusBot` |

**Build:**
- CMake presets: `debug`, `release`, `asan` (ASan + UBSan), `tsan`,
  `windows`. A Clang build lives in `build/clang`.
- Linux dependencies come from system packages (listed in `README.md`). On
  Windows they come from the vcpkg manifest.
- Shaders are compiled by glslc at build time and embedded in the
  executable.

---

## 2. All Execution Loops

### Single-player local loop (`playground_app`; `--scene sprites` for 2D)

**Start-up:**
1. logging;
2. job system;
3. window;
4. Vulkan renderer;
5. `DebugUi`;
6. audio;
7. asset manager;
8. scene.

Shutdown runs in reverse.

**Per frame** (`engine::Application::run`):
1. **Input.** Poll GLFW and snapshot the input. The mouse is hidden from the
   game while it is over ImGui; ImGui takes the keys only while typing.
2. **Fixed steps.** 0..8 steps of 1/120 s. An overloaded machine plays in
   slow motion instead of spiralling. Each step runs `fixedUpdate`:
   1. player input becomes a character move, unless a cutscene locks it;
   2. `PhysicsSystem`: teleports and kinematic targets go into Jolt, Jolt
      steps, and results are written back (previous transforms kept);
   3. contact events become impact sounds;
   4. the cutscene advances one tick and fires that tick's events.
3. **Update** (once a frame):
   - asset uploads finish on the main thread;
   - the camera controller runs, or the cutscene camera with its eased
     handoff;
   - `audioSystem` moves the listener and voices and applies Doppler;
   - the developer UI is recorded (F1).
4. **Extract.** What is visible is copied into `FrameData`, blended by
   alpha (meshes, lamps, particles). Then `Scene::drawHud` adds the HUD's
   rectangles (`FrameData::overlay`). The renderer never reads the ECS.
5. **Render.**

Worker threads decode assets and run Jolt's jobs.

### Vulkan rendering pipeline (`render/src/VulkanRenderer.cpp`)

Two frames are in flight. Each frame:
1. Wait on the slot's fence, acquire an image, and free resources retired
   two frames ago.
   Over-limit lists (meshes, sprites, 256 lamps, particles, HUD
   rectangles) are refused before the acquire.
2. Write the draw list (224 B per mesh instance), sorted sprites, lamps
   (32 B each), particles (48 B), HUD rectangles (32 B) and uniforms into
   persistently mapped buffers.
3. **Shadow pass:** 1 to 3 layers of a 2048² `D32` array, depth only, from
   the sun. One layer: the box is fitted round the scene's bounding
   sphere. Cascades: each slice of the view gets its own sphere-fitted
   box, reaching back to every caster; each mesh is drawn only into the
   cascades it overlaps. Snapped to texels, reverse-Z bias.
4. **HDR scene pass** (`RGBA16F` + depth). One indexed draw per mesh, with
   per-draw data read by GPU address and bindless textures. Shading:
   - Cook-Torrance GGX with normal maps;
   - sun × shadow visibility (normal offset, 3×3 PCF, edge fade;
     cascades cross-faded);
   - point lights from a storage buffer (windowed inverse-square, zero
     at `range`);
   - IBL: irradiance, plus prefiltered specular × the BRDF table;
   - emissive;
   - Erebus Cradle's **procedural surfaces** (`MaterialType`: Armour,
     Terrain, Emissive, Rock, Planet) from world position, no textures;
   - **height and distance fog**, integrated exactly along the view ray.

   The HDR alpha channel holds each pixel's view depth (for depth of
   field). Then the sky (environment cube and the sun's disk; depth "far"),
   then **particles** (one instanced draw, premultiplied blend, depth
   tested, no depth write; with depth of field, a second draw writes their
   depth with a MIN blend).
5. **Bloom:** a half-size mip chain. Going down: a soft-knee threshold,
   Karis average and 13-tap filters. Going up: tent filters. **Depth of
   field:** a half-size 12-tap blur, weighted by each pixel's distance.
6. **Swapchain pass:**
   - **composite:** HDR (mixed with the blur by distance) + bloom →
     exposure → ACES or PBR Neutral → sRGB encoded once;
   - **sprites**, depth-tested against the scene;
   - **HUD:** one instanced draw of screen rectangles (pixel-font text,
     crosshair, letterbox, subtitles, skip prompt), not tone mapped;
   - **ImGui:** the developer UI only.
7. **Submit, present.** An out-of-date swapchain is rebuilt with its HDR,
   bloom and UI resources, with no leaks.

A sprites-only frame skips straight to step 6. Environments (procedural sky
or `.hdr`) are baked into cubes by compute shaders whenever they change.

### Networked `--connect HOST[:PORT]` client loop (`NetScene`; `--headless` = bot)
- **Connecting:** `Hello` → `Welcome` (Playing) or `Reject` (with a
  reason). No welcome within 5 s means Disconnected.
- **Each fixed step:** `pumpNetwork(0)`, then `GameClient::step(input)`:
  1. **quantize** the input exactly as the server will decode it;
  2. **predict:** apply `stepPlayer` now and store it in a 256-entry ring;
  3. **send** it unreliably with up to 8 unacknowledged inputs and the
     newest snapshot tick held;
  4. advance the interpolation clock.
- **Each snapshot:**
  - an out-of-order one is dropped;
  - a delta is rebuilt on its baseline (the client keeps 32);
  - it is buffered for interpolation;
  - **reconciliation:** the prediction at `lastAckedInputSeq` is compared
    with the server's state. If they differ by more than 0.01, rewind to
    the server's and replay the later inputs. The visible jump fades over
    about 0.25 s.
- **Each frame:**
  - the local player is blended between its last two predicted ticks;
  - everyone else is **interpolated** about 14 ticks (117 ms) behind the
    newest snapshot, held (not extrapolated) past it.
- **Co-op cutscene:** the client plays the server's cue on its estimate of
  the server's tick and locks movement locally. Holding Space or Escape
  sends `kButtonSkip`.

### Headless `--server [--port N] [--cutscene-after S]` loop (`app/Server.cpp`)
- **No graphics:** no GLFW, window, Vulkan or job system. Ctrl+C or SIGTERM
  stops it cleanly. It spawns 64 bouncing balls in an ECS.
- **Each loop:**
  1. **`pumpNetwork`** until the next tick is due (at most 8 ms): waiting
     for packets is the sleep.
     - connect: a 3 s handshake deadline starts;
     - Hello: a wrong version or a full server gets `Reject`. Otherwise
       the server spawns a player and sends `Welcome` and `Spawn`s, plus a
       running cutscene to late joiners;
     - Input: queued;
     - disconnect: `Despawn` to the others.
  2. **Co-op cutscene:** S seconds after the first join, a reliable
     `CutsceneStart` goes out, scheduled 36 ticks ahead. Movement is locked
     on the server while it runs. `CutsceneEnd` goes out only when every
     player holds skip.
  3. **0..n `GameServer::step()`s:**
     - inputs are applied through a token bucket (burst 3, at most 12
       queued);
     - balls move;
     - every 6th tick (20 Hz) each client gets its own **Snapshot**: a
       delta against the newest one it confirmed, else full.
  4. Every 5 s, a status line.
- **Shutting down:** goodbye to every client, waiting up to 500 ms, then
  exit 0.

### Erebus Cradle game loop (`--scene erebus`: `app/ErebusGame.cpp`)
- **One `Scene`, its own state machine:** `Screen { SlotSelect, ConfirmDelete,
  NewRecord, Connecting, Playing, Debrief, Hub, Notice }`. While Playing it owns a
  `MissionScene` (a mission, or the Kourou station walked like one) and
  forwards every call to it; menus draw over it in the 5x7 font.
- **Where a record goes** is `erebus::Campaign` (no window): after the slot
  screen and after each mission. Records are `ProfileStore` files
  (`save1..3.dat`), written to a temporary file and renamed.
- **A mission ends:** `Campaign` settles it (reward once, xp every time,
  rank), the record is saved, the debrief shows, then the station.
- **At the station:** E at a terminal → `Campaign` says what that counter
  offers or why it will not serve; THE PAD and the quartermaster open the
  Hub screen.

### Erebus Cradle co-op (`--server --scene erebus`; `--connect HOST --scene erebus`)
- **Server** (`runErebusServer` → `erebus::CoopServer`), no GLFW or Vulkan:
  1. `pumpNetwork` until the next tick (at most 8 ms);
     - Hello: wrong version or full (2 players) → Reject; else the lowest
       free slot, Welcome, and the current Place;
     - Commands: queued per client (`BasicInputQueue<PlayerCommand,1,6>`);
     - Launch (only from the station): everyone moves to that mission.
  2. 120 Hz `step`: one command per player (none: an idle tick, the body
     waits), then `MissionWorld::step`; every 3rd tick (40 Hz) a Snapshot
     to each client (about 700 bytes in Mission 1, floats exact).
  3. Place changes: mission complete + 1 s or failed + 4 s → back to the
     station; the last player leaving → the start place. A cutscene ends
     when every player votes skip.
- **Client** (`erebus::CoopClient`): a replica `MissionWorld` with only its
  own body simulated. Each tick: send the command (with the last few
  repeated), predict with `BasicPrediction<BodyState, PlayerCommand>`
  (the server's motor and Jolt). Each snapshot: reconcile (epsilon 0.01 m,
  replay newer commands), apply the rest of the world, turn changes into
  `MissionEvent`s; others and hostiles glide (`stepReplica`). A new Place is
  held until the game adopts it (`adoptPlace`).
- **The game** (`ErebusGame` with `.coop`): picks a record, joins with its
  loadout, and follows the server's places; a finished mission is settled
  into the local record from this player's operative.
- **Bot** (`--headless`, `runErebusBot`): `erebus::MissionBot` on the
  replica walks to THE PAD, launches Mission 1, plays it, stands 1 s back
  at the station and logs a summary; exit 0 only if the mission was won.

---

## 3. Full Milestone Checklist (commit 1 to now)

These use the user's numbering. "ROADMAP M#" is `ROADMAP.md`'s.

### Foundation (Milestones 0–3)
- [x] **M0: Architecture roadmap** (`d065ae6`): layering, principles,
  milestones, libraries to adopt or avoid, memory strategy.
- [x] **M1: Application shell** (`e99bc6d`; ROADMAP M0)
  - CMake presets, vcpkg manifest, `Result`/`Error`, logging, asserts.
  - GLFW window with resize, minimise and focus; Ctrl+C.
  - Main loop with a renderer slot; exit codes; the no-display error path.
  - Tests: core, app, `app_no_display`.
- [x] **M2: Vulkan bring-up** (`29f1a83`; ROADMAP M1)
  - Instance with validation and a counting debug messenger.
  - Surface; GPU selection that logs every rejection.
  - Logical device and queues. Every failure names its step.
  - Tests: gpu_tests.
- [x] **M3: Swapchain and first triangle** (`dcee23d`; ROADMAP M1)
  - Swapchain with resize and out-of-date handling.
  - Shaders compiled at build time and embedded.
  - Dynamic rendering; synchronization2; frames in flight.

### Engine core (Milestones 4–6)
- [x] **M4: ECS, fixed step, input** (`bea4444`, `3a128f3`, `9a2f847`;
  ROADMAP M3)
  - Sparse-set ECS with generational entities.
  - 120 Hz fixed step with interpolated drawing; live log.
  - Input with edges and a latch; actions (WASD, arrows, fire); a player;
    world bounds; release on focus loss.
  - Tests: ecs (26), input (15), `keyboard_e2e` (real X11 keys).
- [x] **M5: GPU memory and renderer foundations** (`abf570d`, `5338dae`;
  ROADMAP M2)
  - VMA; buffers with staging upload.
  - **25,000 sprites in one instanced draw.**
  - Reverse-Z `D32` depth with translucent sorting.
  - Orthographic/perspective camera through a UBO; `screenToWorld` mouse
    picking; frame capture.
  - Tests: render (12), camera (16), `camera_e2e`.
- [x] **M6: Job system and async assets** (`92332f1`)
  - `JobSystem` (futures, counters, `parallelFor` with helping waits).
  - `AssetManager` (decode on workers, finalize on the main thread, budgets,
    cache, cancellation, stale handles).
  - The TSan preset.
  - Tests: job (10), asset (10), also under TSan.

### Milestone 7: 3D PBR, IBL, shadows, post-processing (`f70d690` … `8f0d485`)
- [x] Textures with GPU-built mips; anisotropic samplers; device-local
  meshes; **bindless** textures.
- [x] Metallic-roughness **PBR** with normal maps; double-sided materials.
- [x] **glTF 2.0** (`.gltf`/`.glb`; generated normals and tangents; node
  transforms; required extensions refused).
- [x] Orbit and fly camera.
- [x] **Image-based lighting** baked on the GPU (procedural sky or `.hdr`),
  the BRDF table, and a skybox with the sun's disk.
- [x] **HDR** target, **sun shadow map** (texel-snapped, bias + normal
  offset, PCF), **bloom** (Karis), **ACES / PBR Neutral**, sRGB exactly
  once on `_SRGB` and `_UNORM` swapchains, emissive, leak-free resize.
- [x] The DamagedHelmet demo (removed in Part 2: CC BY-NC; a generated
  trophy replaced it).
- Tests: gltf (14), ibl (5), shadow (6), mesh (11), environment (6),
  postfx (9). All read real GPU pixels back.

### Milestone 8: networking and prediction (`dc700ba`, `9d89089`, `ac2e22a`)
- [x] **`net/`:** ENet behind pimpl, two channels, bit packing,
  quantization, simulated latency, jitter and loss.
- [x] **Headless `--server`** at 120 Hz.
- [x] **`game/`:**
  - handshake with a version check and Reject reasons, plus a half-open
    timeout;
  - reliable Spawn/Despawn;
  - per-tick input streaming with redundancy and a rate limit;
  - **prediction and reconciliation**, and **interpolation**;
  - **delta snapshots**: a still world goes from 557 to 20 bytes.
- [x] The windowed `--connect` client and a headless bot.
- Tests: net (15), game (17, including 2,000 random delta round trips),
  netsync (7: a server and two clients over 40 ± 10 ms and 10% loss
  converge exactly; also rejection, timeout, speed hack, 2.4 s ping),
  `server_e2e`, `netclient_e2e`.

### Physics (`d39fbba`)
- [x] Jolt 5.3.0 vendored and built deterministic (`cmake/jolt`);
  `PhysicsWorld`; the job bridge.
- [x] `Transform3D`, `RigidBody`, `Collider`, `CharacterController`,
  `PhysicsSystem` (teleports, kinematic targets, interpolation).
- [x] Demo:
  - every solid thing a body: floor, crates, a turning kinematic crate, a
    falling stack, a ramp, stairs;
  - walk mode with jumping;
  - hitscan shooting with impulses;
  - picking.
- Tests: physics (18: free fall vs ½gt², resting, restitution, pushing,
  walking, jumping, slopes, stairs, walls, masked raycasts, bit-exact
  1-vs-4-thread determinism, ECS sync, contacts), `physics_e2e`.

### ImGui inspector and profiling (`54cffcf`)
- [x] `UiOverlay` (render pass, its own descriptor pool, survives resizes).
- [x] `DebugUi` (F1 toggles it).
- [x] `Editor`:
  - Hierarchy, clipped so 25k entities are fine;
  - Inspector for live component editing;
  - Profiler: frame graph, phase timings, draw calls, physics, netcode.
- [x] `SceneSerializer` (JSON, all-or-nothing loading) with Save/Load
  (Ctrl+S, Ctrl+O).
- [x] The 3D scene became ECS-driven (`Name`, `MeshRenderer`, `Material`,
  `Light`).
- Tests: scene (6), `ui_e2e` (0 validation errors with the UI open).

### Spatial audio (`9a9f28a`)
- [x] `AudioEngine` over miniaudio (device, null device, or manual).
- [x] `synth` effects.
- [x] `AudioSource`, `AudioListener`, `audioSystem` (follows entities,
  Doppler, ignores teleports).
- [x] Physics contact events drive impact sounds; lasers, crate knocks,
  humming lamps.
- Tests: audio (12: attenuation and panning measured in the mix, Doppler
  within 1%).

### Cutscenes and sequencer (`752eed5`)
- [x] `CutsceneSequence`:
  - Catmull-Rom camera paths, slerped rotations, eased FOV;
  - events with `fireOnSkip`;
  - subtitles;
  - loaded from JSON.
- [x] `CutscenePlayer`: on the 120 Hz step, events fire on exactly tick
  ⌈T·120⌉; hold-to-skip takes 90 ticks; the camera handoff to the player
  takes 0.6 s.
- [x] HUD: letterbox, subtitles, skip prompt (now in the pixel font,
  `render/Overlay.h`; the ImGui version, `engine/Hud.h`, is gone).
- [x] **Solo:** C or `--cutscene`. It starts and skips immediately on the
  local world.
- [x] **Co-op** (protocol v4): reliable `CutsceneStart`/`CutsceneEnd` on
  server ticks, the server's movement lock, a **unanimous** skip vote, and
  late joiners told.
- Tests: cutscene (9), co-op case in netsync, `cutscene_e2e`,
  `coop_cutscene_e2e` (a server and two bot processes agree on both ticks).

### Visual parity (ROADMAP M4): **partly done, not finished**
- [x] HDR target, IBL, bloom, tone mapping, composite, emissive (from M7).
- [x] Erebus Cradle's **procedural materials** (Armour, Terrain, Emissive,
  Rock, Planet): `Material::type`, `secondaryColour`, `wear`, `capExtent`,
  `anisotropy`; `render/shaders/procedural.glsl`. Generated meshes
  (`render/Primitives.h`) with Erebus Cradle's terrain blend. Demo:
  `--scene surfaces` (`docs/surfaces.png`). This commit.
- [x] **Fog**: exact exponential height fog × a linear start→end ramp, sun
  inscatter, in the HDR pass (`render/Fog.h`, `fog.glsl`). This commit.
- Tests: material (11, CPU: packing, clamping, fog maths against numeric
  integration, mesh generators against Erebus Cradle's code),
  material_render (8, GPU pixels: every surface, fog pixel-for-pixel
  against `fogAmount`, 0 validation messages), `surfaces_smoke`.
- [x] **HUD text** in Erebus Cradle's 5×7 font (`render/Font.h`, 63
  glyphs) and its HUD pieces (`render/Overlay.h`: text, wrap, crosshair,
  letterbox, subtitle, skip prompt), one instanced draw, no ImGui. The
  cutscene HUD moved onto it (`Scene::drawHud(overlay, screen)`). This
  commit.
- [x] **Point lights** (`FrameData::pointLights`): up to 256 a frame in a
  storage buffer (set 0 binding 1). This commit.
- [x] **Cascaded shadows** (`shadows.cascades` 1–3, `maxDistance`,
  `splitLambda` 0.7, `cascadeFade`): Erebus Cradle's split scheme, sphere
  fitting quantised to 1/8 m, per-cascade caster culling. Default 1 keeps
  the old single map. This commit.
- [x] **Depth of field** (`FrameData::depthOfField`, Erebus Cradle's
  focus 16 / range 60). This commit.
- [x] **Particles and dust motes** (`engine/Particles.h`: emitters, bursts,
  presets `dustMotes`, `sparks`, `impactPuff`). This commit.
- Tests: effects (26, CPU: font bits, text rectangles, wrap, crosshair,
  subtitle and prompt layout, split depths against Erebus Cradle's
  formula, every view slice inside its cascade, caster depth reach,
  packing, particle rate/lifetime/gravity/drag/seed/motes),
  effects_render (10, GPU pixels: lamp fall-off and range, 256 lamps and
  the 257th refused, shadows near/middle/far each in its own cascade,
  none past `maxDistance`, depth of field far vs near, particles
  added/hidden/opaque/streaked/in focus, the HUD's exact glyph pixels, 0
  validation messages). Demo: `--scene surfaces` (`docs/effects.png`; V
  toggles depth of field, G fires at the wall).
- [ ] Exit test: one mission rendered by both builds, compared.

### Erebus Cradle port, Part 1: content and Mission 1 (`2ec2da3` and the next commit)
- [x] **`.cfg` content** (`game/erebus/Content.h`): missions and weapons,
  every key the original reads, with its defaults and quirks; problems
  become warnings with file and line. All 36 missions and 125 weapons
  load with 0 warnings. A scratch build of the original's own parser gave
  an identical 1,046-line dump.
- [x] **The HOME site** (`Site.h`, from `Sites.cpp`): 176 parts, 5
  triggers, 6 objectives, 2 weapon drops, 12 hostile places; identical to
  the original's. Only `home` is ported (the other sites are Part 2+).
- [x] **Drawing** (`SiteRender.h`): parts → `MeshInstance` on one unit box
  in their `MaterialType`; a lamp by each lit panel of 0.25 m² or more,
  placed on its open side (42 in HOME).
- [x] **Movement** (`PlayerMotor.h`): `Player::update` with every number
  (walk, sprint, crouch, jump, slide, wall run, wall kick). Jolt moves the
  capsule: `CharacterController` gained `verticalVelocity` (the game owns
  gravity) and `stickDownDistance`.
- [x] **Mission rules** (`MissionWorld.h`): static Jolt boxes, triggers,
  objectives, pickups, the radio queue, as `Game.cpp`. `ActionMap`
  controls (`erebusControls()`).
- [x] **Cutscenes** (`Cutscenes.h`): `scene` lines → `CutsceneSequence`
  and JSON. The cutscene player now treats two keys at the same time as a
  cut.
- [x] **`--scene mission [--mission ID]`** (`app/MissionScene.h`): sky,
  sun, ambient, fog, 3 cascades, lamps, bloom, dust; mouse look (0.09°/px,
  click captures, Escape releases: `Window::setCursorCaptured`); the HUD
  (objective, hint, radio box, pickup note, letterbox); synthesised radio,
  pickup and chime sounds. `docs/mission.png`, `docs/mission-cutscene.png`.
- Tests: erebus_content (13), erebus_mission (15: movement numbers, slides,
  wall runs, Jolt stepping and walls, the whole mission walked start to
  finish headless), a cutscene cut case, `mission_smoke` (240 frames, 0
  validation errors).
- Not yet: hostiles, weapons firing, health, menus, saves, hub, co-op
  (Part 2, below).

### Erebus Cradle port, Part 2: the game and co-op (`b00efe4` … this commit)
- [x] **All content** (`Content.h`): enemies, doctrines, crew, ranks,
  armour, ships, planets; 0 warnings; a dump of every field matches the
  original's parser.
- [x] **Records** (`Profile.h`): three slots, the original's key = value
  format (byte-identical to a save the original writes), atomic writes.
  Campaign rules: track cleared, xp held at the campaign-gated rank, rank
  settling, the next campaign mission.
- [x] **Combat** (`Combat.h`, `MissionWorld.h`): weapons (magazine,
  reserve, reload, pellets with the original's hash spread, pierce, head
  and body hits, walls stop rounds), launcher splash, Hostile AI (asleep
  until triggered, chase, attack, sidestep), health with doctrine and
  armour, the harness (3 charges), mission failure, drops. **Change:** a
  ranged Cyber needs line of sight (the original shot through walls).
- [x] **Game flow** (`--scene erebus`, `ErebusGame`, `Campaign.h`): slot
  select, new record, Mission 1, debrief, the Kourou hideout (`Site.h`:
  the hall and crew terminals), the hub (route, gear bench), all in the
  5x7 font. `--slot N`, `--save-dir PATH`. `docs/erebus-hideout.png`.
- [x] **Co-op** (`Coop.h`, `CoopProtocol.h`, `Bot.h`): see §2. Prediction
  and the input queue became templates shared with the 2D game.
  `--server --scene erebus [--mission ID]`, `--connect HOST --scene erebus
  [--headless]`.
- [x] **The Damaged Helmet removed** (and every reference); a generated
  trophy on the pedestal; the four screenshots that showed it retaken.
- Tests: erebus_game (11), erebus_combat (16: a bot plays Mission 1 from
  waking to the street clear), erebus_coop (5: wire round-trips, version
  and full-server refusals, two clients over UDP from the hideout through
  Mission 1 and back, prediction over 40 ms and 10% loss ending 0 m from
  the server), erebus_content (14), `erebus_smoke`, and e2e
  `erebus_coop` (a server and two headless bots over 20 ms and 2% loss:
  all 12 Cybers killed, both back at the hideout, 0.0000 m prediction
  error) and `erebus_netgame` (the windowed game with its own record on a
  co-op server; a won mission is banked into that record).
- Not ported: Space (the star map), the Cradle (orbital station), the
  sites of missions after HOME, the upgrades / appraisal / shipyard
  counters, lag compensation (hits are judged on the server's present).

### Erebus Cradle port, Part 3, stage 1: the other missions (this commit)
- [x] **Levels** (`Site.h`): `buildMissionSite` picks the level for a
  mission as the original's `Game::init` does: a hand-built site
  (`layout`), an expedition (`buildExpedition`, a port of `Sites.cpp`:
  areas, doors, cover, lamps, ammo and medkits, cores, ground markers,
  each area's Cybers in their own group) or an arena (`buildArena`, a port
  of `Level::build`; its cover uses a fixed generator instead of glibc's
  `rand()`, so the layout is the same everywhere). Arena floors are drawn
  with `render::terrainPlane`. Open worlds, the pit and the tuning are
  refused by name.
- [x] **Stages** (`MissionWorld`): clear, reach, hold, uplink (the clock
  runs only while someone is in the ring), collect cores, destroy targets,
  champion, sequence (the taps sing their order; a wrong one brings every
  tap back), boss. Reinforcements from the area's walls, the boss when the
  waves are down (arena) or when you walk into its room (expedition), and
  the original's completion rules.
- [x] **The field ability** (Q or E): AEGIS BARRIER (the Bulwark's: the
  view turns down to the left hand, which comes up palm up and turns, a
  screen lighting on the gauntlet; the right forefinger swipes it up and
  it projects in front of you as a menu; the right hand swipes it left,
  left, left, then right, back to the shield's page, and taps it. At the
  tap, 300 points of shield (taken before health) and the view swings out
  in front of you to watch see-through armour in your own shape climb
  your body, feet to head. Its numbers are `kAegis` in `MissionWorld.h`,
  its drawing `app/MissionSceneAegis.cpp` and the armour
  `appendAegisShell` in `app/Figures.cpp`, drawn with the renderer's
  see-through glow pass, `MeshInstance::glow`; the arms both abilities
  share are in `app/MissionHands.h`), SYSTEMS BREACH (the Oracle's: the view turns to the
  right gauntlet, the left forefinger keys a four-digit code on its
  screen, the hand turns palm up and a disc rises out of the glove; the
  left hand flicks it out where you look, and every Cyber within 7 m of
  where it goes off is stunned 17.5 s, a boss 6 s. Its numbers are
  `kBreach` in `MissionWorld.h`, its drawing `app/MissionSceneBreach.cpp`),
  PHASE STEP (the
  Wraith's: the view tips up and the right finger draws a zigzag, the view
  levels and goes to third person, and the Wraith teleports to each corner
  of the zigzag with a dagger slash, putting down everything within 2.5 m
  of the path (a boss takes 2000); the next shot counts as a headshot.
  Its numbers are `kPhaseStep` in `MissionWorld.h`, the camera's
  `kPhaseCam*` in `app/MissionScene.cpp`).
- [x] **Gun basics** (the gun in your hands, now held in two armoured
  hands): each of the eleven kinds kicks its own way on a spring, so fast
  fire stacks (a pistol's slide blows back, an SMG chatters, a shotgun
  shoves and is pumped by the left hand, a sniper's bolt is worked by the
  right, a grenade launcher's drum turns, ARC LANCE's rings dim and
  refill), and spent cases fly from the port. Each kind has its own
  reload: pistol and SMG drop the empty and seat a new one with the heel
  of the hand (an empty pistol's slide stays locked back until it is
  racked); rifle, marksman and WHISPER (quietly, no slap) pull the
  magazine, fetch one and seat it, racking the charging handle when the
  gun ran dry; the sniper's bolt goes up and back round the magazine
  change; MAUL-12 is rolled over and takes its shells one at a time; the
  LMG's feed cover opens, the box is changed, the belt is laid and the
  cover slammed; the launcher is tipped up and a rocket pushed into the
  back of the tube; the grenade launcher's drum swings out and takes its
  grenades one by one; ARC LANCE kicks out its spent cell, takes a fresh
  one and its rings come up with arcs crackling. The swap lowers the old
  gun out of frame and draws the new one up; the sprint carries it
  across the body (a pistol down at the side); an empty gun's trigger
  clicks and the gun is turned to look at. The numbers are
  `game/erebus/GunMotion.h`; the moving parts `app/ViewModel.cpp`; the
  springs, beats, cases and arms `app/MissionSceneGun.cpp`. Purely what you
  see: nothing in the world's rules changed (a gun can still fire the
  moment it is selected; the draw snaps up when it does).
- [x] **The Marauder's and Scarab's attacks** (`attack = aim | lunge`,
  `takes_cover`, `climbs` in `content/enemies/*.cfg`; timings in
  `kCyber`, `Combat.h`). The Marauder plants its feet, raises its forearm
  cannon level with the other hand bracing it, holds while the muzzle
  charges (`aimHold`, never a snap shot) and fires a bolt you can see come
  at you, rocking back from the kick. In range near a crate it walks
  behind it: low cover, it crouches (its hit spheres drop with it,
  `duck`) and comes up to fire; tall cover, it stands hidden near an edge
  and steps out past it to fire; flanked, it goes back to where it last
  saw you rather than straight at you into the crate. The Scarab (still the
  flyer body, now with mandibles) coils, darts in, bites when its jaws
  close (a target that stepped away is missed) and springs back; it goes
  up and over anything 0.45 to 2.8 m tall in its way (arena walls are 6 m)
  and drops off the far side; one giving chase brings the idle ones within
  14 m, and the swarm keeps 1 m apart. Poses travel in co-op (protocol
  1009, one bit for a Cyber with none). Drawing in `app/Figures.cpp`.
- [x] **The Thrall's, Drone's, Warden's and Colossus's attacks, waking up
  and arriving** (`attack = swing | dive | track | cannon`, `slams` in
  `content/enemies/*.cfg`; timings in `kCyber`, `Combat.h`). The Thrall
  hauls its arm back over its shoulder (the tell, its fist lighting), steps
  in and brings it down and across; back off in the wind-up and it misses.
  The Drone circles you, climbs, swoops at where you were and pulls up
  through, leaving a streak; step aside as it commits and it misses (its
  height, `lift`, is in the hit spheres and in lag compensation's history).
  The Warden settles behind cover and comes up in time to hold a red
  targeting beam on you; the beam follows at `trackSpeed`, and the shot goes
  down it, so a target that keeps moving is missed. The Colossus braces and
  swings its twin cannon round off its back before a heavy shell (smoke at
  the barrels); within `slamRange` it raises both arms and smashes the
  ground, a shockwave that hurts everyone within `slamRadius` (the view
  shakes, dust goes up). Every sleeper kneels slumped, optics all but out,
  and when its trigger fires (or it is shot) gets up: the optics stutter
  on, the head comes up, a hand pushes off a knee, a shudder; it cannot
  move or hit until it is up (`wakeSeconds`). Reinforcements arrive off a
  landing ship that comes in, hovers with its bay lit and drops them on a
  line of light (`Hostile::arrive`). `wave <enemy> <count> [radius] marsh`
  puts a wave under the floor (THE CAUSEWAY's Marauders): out of reach till
  somebody comes within `marshNotice` (the three come up together) or their
  encounter wakes (in threes, `marshStagger` apart). Protocol 1010. The
  co-op test bot behind its squadmate now waits rather than shoving it.
- [x] **Loot**: `maybeDropWeapon`'s odds and pool (field weapons up to the
  player's rank tier, none owned); picked up, or swept up at the end, and
  banked into the record like a pickup.
- [x] **HUD**: the objective's live line (counts, clock, percentages), a
  waypoint arrow with the label and distance, the boss bar, shield and
  ability cooldown. Every new thing travels in co-op snapshots.
- Tests: `erebus_levels_tests` (7): all 25 playable missions build the
  same way twice with the player in the open; the refused modes; a
  scripted player finishes every one (all stage kinds and every boss);
  an arena's waves then its boss; the uplink clock; the three abilities;
  loot. `erebus_mission_tests`' refusal test now checks modes and unknown
  layouts.

### Docs, tooling and handoffs
- [x] `README.md`, `ROADMAP.md`, this file.
- [x] 16 screenshots in `docs/` (`shadows-bloom`, `physics-scene`,
  `editor` and `cutscene` retaken with the trophy; `erebus-hideout` new).
- [x] `tools/make_demo_assets.py`.
- [x] The cloud setup script installs every package.
- [x] Handoff commits: `85607a0`, `ae41212`, `b2c314a`, `5da6f36`,
  `566c459`, `e65e43e`, `8f0d485`, `e44faf6`, `c1d92be`, `bc1808a`,
  `93a8501`, `7ea77ea`, and this one.
- [x] `7ea77ea` also made `physics_e2e` and `cutscene_e2e` wait on the
  game's log, so they pass on a heavily loaded machine.

**Build matrix:** debug and release 46/46, ASan+UBSan Erebus 9/9 (Erebus port Part 2); debug, release and ASan+UBSan 40/40 (Erebus port Part 1); debug 37/37 (after Visual Parity steps 1–4); 35/35 at `d106dd4`; 32/32 at `8d462fc`. Release, Clang and ASan+UBSan were
32/32 at `752eed5`; since then only two e2e scripts changed, both
re-verified in debug. TSan: the threaded suites (jobs, assets, physics,
audio) with 0 races. All builds at `-Werror`.

---

## 4. Game-Readiness Gap Analysis (Erebus Cradle)

**The verdict, in one line:** the **engine core is done and well tested**,
and **Erebus Cradle's first mission runs on it, alone or in two-player
co-op**, from the slot screen through Mission 1 to the hideout and hub.
What is missing is the rest of the game's content: Space, the Cradle,
the other sites, and the side-by-side visual exit test.

Nothing has run on Windows or on a real GPU.

Legend: ✅ have it, tested · 🟡 partial · ❌ missing · ⚠️ unverified.

### Platforms and shipping
| Item | Status | Notes |
|---|---|---|
| Windows / MSVC build | ⚠️ never built | The `windows` preset and vcpkg manifest exist. Untested: MSVC warnings, the vcpkg ports (tinygltf, stb, ENet, Jolt, imgui, miniaudio), and vcpkg's Jolt determinism settings. |
| Physical GPU | ⚠️ never run | Only Mesa llvmpipe (CPU) under Xvfb, about 83 ms a frame for the 3D scene. Real frame times and driver quirks are unknown. |
| Real sound card | ⚠️ never heard | Mixing, 3D sound and the null device are tested. |
| Real network (LAN, Wi-Fi, NAT) | ⚠️ loopback only | Bad networks are simulated. |
| High-DPI, gamepads | ❌ / ⚠️ | No gamepad input yet (`ActionMap` is ready for it). Erebus Cradle doesn't use one either. |
| Non-commercial assets | ✅ | The DamagedHelmet (CC BY-NC) is gone. Every asset is generated or Erebus Cradle's own. |
| Netcode security | ❌ | No authentication or encryption; IPv4 only. |
| Packaging / installer | ❌ | No install or release packaging. |

### Rendering and visual parity (needed for the port)
| Item | Status | Notes |
|---|---|---|
| Procedural surfaces | ✅ | All five `MaterialType`s; `DrawItem`'s tint2 → `secondaryColour`, wear, capExtent, anisoStrength → `anisotropy`. Pixel-tested. |
| Fog | ✅ | In the HDR pass (`pbr.frag`), not post: it needs each pixel's world position, which the composite pass doesn't have. Pixel-tested against the C++ `fogAmount`. |
| Depth of field | ✅ | `dof.frag`'s 12 taps at half size; view depth in the HDR alpha; particles write theirs. Pixel-tested. |
| Cascaded shadows | ✅ | 3 cascades as in `CascadedShadowMap` (split lambda 0.7, 1/8 m quantised spheres), cross-faded. Pixel-tested near, middle, far. |
| Point lights | ✅ | 256 a frame, looped per pixel. Clustered lights are a later optimisation (ROADMAP M6). |
| Dust motes | ✅ | `particles::dustMotes`, with `motes.vert`'s sway. |
| HUD / on-screen text | 🟡 | The 5×7 font and the HUD's building blocks are ported and pixel-tested. The mission text, health, harness, ammo, the squad's health and every menu are ported; the radar is not. |
| Particle effects | ✅ | CPU-simulated, one instanced draw; sparks streak, puffs cover. |
| Culling, pipeline cache, debug names | ❌ | Not needed to start the port; needed for performance later. |

### Animation and cutscenes
| Item | Status | Notes |
|---|---|---|
| Cutscene camera splines | ✅ | Catmull-Rom positions, slerp, eased FOV, handoff. |
| Subtitles | ✅ | Speaker, text and fades in the HUD. |
| Solo skip and co-op skip | ✅ | Solo is immediate and local. Co-op is server-scheduled with a unanimous vote. |
| Cutscene entity animation | ❌ | Cutscenes move only the camera. Events can trigger scene code. |
| Skeletal / skinned animation | ❌ | glTF skins and animation clips aren't loaded. **Not needed for the port**: Erebus Cradle's crew and enemies are built from primitive parts and moved in code. Needed only for future authored characters. |
| Keyframe animation of entities | ❌ | A small transform-track player (reusing the cutscene's curves) would cover doors, lifts and turrets. |

### Game layer
| Item | Status | Notes |
|---|---|---|
| Game state machine | ✅ | `ErebusGame` runs slot select, new record, mission, debrief, both stations, the crew's posts, space, and online (social screen). |
| Menus / pause | ✅ / 🟡 | Slot select, new record, debrief, the hub's route and gear bench. No pause menu (the original has none in co-op either). |
| Save games / profiles | ✅ | `Profile` and `ProfileStore`: three slots, byte-identical to the original's files. |
| Content (`.cfg`) loading | ✅ | Every type: missions, weapons, enemies, doctrines, crew, ranks, armour, ships, planets; 0 warnings. |
| AI | ✅ | `Hostile` (sleep, chase, attack, sidestep) as the original; every enemy type, structures and bosses run in the 25 playable missions. |
| Collision | ✅ | The HOME and Kourou sites' boxes are static Jolt bodies; players are Jolt characters with Erebus Cradle's movement, on the co-op server too. |
| Audio content | ✅ | All of `Audio.cpp`'s recipes (73 effects, 5 loops) in `game/erebus/Sounds.cpp`, played by `app/ErebusAudio`. |
| Online | ✅ | Copies of places (12 each), squads, friends, PvP, the Tuning, space, LAN discovery and hosting, several servers, lag compensation. No authentication or encryption. |
| Localisation | ❌ | Not needed now. |

---

## 5. Remaining Roadmap, in order

1. **Visual parity (ROADMAP M4).** Do this first: it's the exit test before
   the port.
   1. ~~**Procedural materials**~~ (done).
   2. ~~**Fog**~~ and ~~**depth of field**~~ (done).
   3. ~~**Bitmap-font HUD text**~~ (done); the network HUD (ping,
      corrections) can now use it.
   4. ~~**Three shadow cascades**, point lights, dust motes, particles~~
      (done).
   5. **Exit test:** one mission rendered by both builds, compared side by
      side (folds into the Mission 1 port below).
2. ~~**The game layer.**~~ (done in the port: `ErebusGame`'s screens,
   every `.cfg` type, records, menus).
3. **Port Erebus Cradle (ROADMAP M5)**, seam by seam, keeping `../cpp`
   building:
   1. ~~draw lists (`DrawItem` → `MeshInstance`)~~ (done);
   2. ~~input → `ActionMap`~~ (done);
   3. ~~`Level::colliders()` → static Jolt boxes; the player →
      `CharacterController`~~ (done, for site levels);
   4. ~~content~~ (every type done);
   5. sounds → `AudioEngine` (the mission's UI and combat sounds are
      synthesised; the original's sound files are not loaded yet);
   6. ~~`Cutscene.cpp` → `CutsceneSequence` JSON~~ (done);
   7. ~~weapons, hostiles, health~~ (done);
   8. ~~co-op → `net/` and `game/`, with physics and weapons on the
      server~~ (done; lag compensation still to do).

   ~~Exit test: Mission 1 "HOME" playable start to finish, then the hub,
   then a two-client co-op session~~ (done, Part 2).

   ~~**Part 3, stage 1:** the other missions (expeditions, arenas, every
   stage, bosses, abilities, loot)~~ (done).

   ~~**Part 3, the rest:** space, the Cradle, the counters, open worlds,
   PvP and the Tuning, sounds, radar, online, lag compensation, the
   whole-journey test~~ (done, branch `claude/scifi-game-classes-c2ljc6`).
4. **Before shipping:**
   - a Windows/MSVC build and a physical-GPU run (fix whatever they find);
   - ~~remove the DamagedHelmet~~ (done);
   - netcode authentication and encryption;
   - packaging.
5. **Later (ROADMAP M6):** clustered point lights, volumetrics, TAA,
   contact shadows, SSR; skeletal animation if authored characters arrive;
   Tracy; editor undo.

**To resume, tell the next session:** "Read `aedans-playground/HANDOFF.md` on
branch `claude/scifi-game-classes-c2ljc6`, confirm `xvfb-run -a ctest --preset
debug` passes (if configure cannot find a package, install the list in
`README.md`; `xdotool` is needed for the e2e tests), then pick up §5 item 4
(a Windows/MSVC build and a real-GPU run first), or the user's next
request."

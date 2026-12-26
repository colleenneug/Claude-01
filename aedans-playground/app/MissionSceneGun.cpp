// =============================================================================
//  MissionSceneGun.cpp — the gun basics, as you see them (game/erebus/
//  GunMotion.h has the numbers): the kick of each kind of gun run on a
//  spring, so fast fire stacks; the reload of each kind, with its sounds on
//  its beats (the magazine out, the new one in, each shell); the swap, the
//  old gun lowered out of frame and the new one drawn up; the sprint; the
//  click of an empty gun; the spent cases thrown from the port; and the two
//  arms that do all of it.
// =============================================================================

#include "MissionHands.h"
#include "MissionScene.h"

#include "playground/game/erebus/GunMotion.h"
#include "playground/game/erebus/PlayerMotor.h"

#include <algorithm>
#include <cmath>

#include <glm/ext/matrix_transform.hpp>
#include <glm/geometric.hpp>
#include <glm/gtc/quaternion.hpp>

namespace playground::app {

namespace erebus = game::erebus;
using hands::ArmPose;
using hands::Shapes;
using hands::ViewFrame;

namespace {

constexpr f32 kCasingSeconds = 0.9f;

f32 random01(u32 seed) noexcept { return (hands::jitter(seed, 77u) + 1.0f) * 0.5f; }

// An arm drawn at `scale` of its size: the gun in your hands is a small
// model close to the eye, so its hands are too. The arm is posed at full
// size in a copy of the world blown up round the eye (where it looks the
// same), then shrunk back.
void drawGunArm(const Shapes& s, const ViewModelHand& h, bool right, const ViewFrame& v, f32 scale, glm::vec3 seam) {
  const auto big = [&](glm::vec3 p) { return v.eye + (p - v.eye) / scale; };
  ArmPose a;
  a.along = h.along;
  a.back = hands::orthoTo(h.back, h.along);
  const glm::vec3 palm = big(h.palm);
  a.wrist = palm - a.along * 0.05f + a.back * 0.024f;
  // The forearm runs back from the wrist toward the body and down out of
  // the frame, the right arm's to the right and the left's to the left.
  const f32 side = right ? 1.0f : -1.0f;
  const glm::vec3 fore = glm::normalize(-a.along * 0.55f + v.r * (0.3f * side) - v.u * 0.75f - v.f * 0.25f);
  a.elbow = a.wrist + fore * 0.3f;
  a.curl = {h.trigger, h.curl, std::min(1.0f, h.curl + 0.04f), std::min(1.0f, h.curl + 0.08f)};
  a.thumbCurl = std::clamp(h.curl * 0.9f, 0.0f, 1.0f);
  const usize first = s.frame.meshes.size();
  // A worn grey glove: the abilities' black leather vanishes against a dark gun.
  static const render::Material glove{.type = render::MaterialType::Textured,
                                      .baseColourFactor = glm::vec4(0.16f, 0.15f, 0.14f, 1.0f),
                                      .metallicFactor = 0.0f,
                                      .roughnessFactor = 0.7f};
  hands::drawArm(s, a, right, glm::normalize(v.r * (0.25f * side) - v.u * 0.85f - v.f * 0.45f), seam, nullptr, &glove);
  const glm::mat4 shrink = glm::translate(glm::mat4(1.0f), v.eye) * glm::scale(glm::mat4(1.0f), glm::vec3(scale)) *
                           glm::translate(glm::mat4(1.0f), -v.eye);
  for (usize i = first; i < s.frame.meshes.size(); ++i) s.frame.meshes[i].transform = shrink * s.frame.meshes[i].transform;
}

// The arms model (GunModels.h) holding the model gun: each hand put where
// the view model wants that hand, each forearm run back from its wrist the
// way the boxes' forearms go, fingers curled round the grip. Drawn at the
// gun's own scale, so the hands are the right size for it.
void drawModelArms(render::FrameData& frame, const ArmsModel& arms, const ViewModelOut& out, const ViewFrame& v) {
  const engine::Skeleton& sk = arms.model->skeleton();
  const f32 s = out.modelScale;
  // The arms' own space: +z ahead, +y up, +x to their left, at the eye.
  glm::mat4 place(1.0f);
  place[0] = glm::vec4(-v.r * s, 0.0f);
  place[1] = glm::vec4(v.u * s, 0.0f);
  place[2] = glm::vec4(v.f * s, 0.0f);
  place[3] = glm::vec4(v.eye, 1.0f);
  const glm::mat4 toArms = glm::inverse(place);
  engine::Pose pose = engine::restPose(sk);
  const glm::mat4& rootWorld = arms.rest.world[static_cast<usize>(arms.root)];
  for (usize side = 0; side < 2; ++side) {
    const bool right = side == 0;
    const ViewModelHand& h = right ? out.right : out.left;
    // The forearm's way back from the wrist, in the world (as drawGunArm).
    const f32 sideSign = right ? 1.0f : -1.0f;
    const glm::vec3 foreWorld = glm::normalize(-h.along * 0.55f + v.r * (0.3f * sideSign) - v.u * 0.75f - v.f * 0.25f);
    // Into the arms' space (directions renormalised: `place` has the scale).
    const glm::vec3 palm = glm::vec3(toArms * glm::vec4(h.palm, 1.0f));
    const glm::vec3 along = glm::normalize(glm::mat3(toArms) * h.along);
    glm::vec3 back = glm::mat3(toArms) * h.back;
    back = back - along * glm::dot(back, along);
    back = glm::length(back) > 1e-5f ? glm::normalize(back) : glm::vec3(0.0f, 1.0f, 0.0f);
    const glm::vec3 armDir = -glm::normalize(glm::mat3(toArms) * foreWorld);  // elbow toward wrist
    // The hand bone runs down the fingers (its y); the back of the hand is
    // its -x on the right hand and its +x on the left, as modelled.
    const glm::vec3 hx = right ? -back : back;
    glm::mat4 handM(1.0f);
    handM[0] = glm::vec4(hx, 0.0f);
    handM[1] = glm::vec4(along, 0.0f);
    handM[2] = glm::vec4(glm::cross(hx, along), 0.0f);
    const glm::vec3 wrist = palm - along * 0.06f + back * 0.022f;
    handM[3] = glm::vec4(wrist, 1.0f);
    // The forearm's roll follows the hand's, so the wrist does not twist.
    glm::vec3 fx = hx - armDir * glm::dot(hx, armDir);
    fx = glm::length(fx) > 1e-4f ? glm::normalize(fx) : glm::vec3(right ? -1.0f : 1.0f, 0.0f, 0.0f);
    glm::mat4 foreM(1.0f);
    foreM[0] = glm::vec4(fx, 0.0f);
    foreM[1] = glm::vec4(armDir, 0.0f);
    foreM[2] = glm::vec4(glm::cross(fx, armDir), 0.0f);
    foreM[3] = glm::vec4(wrist - armDir * arms.forearmLength, 1.0f);
    placeNode(pose, arms.forearm[side], rootWorld, foreM);
    placeNode(pose, arms.hand[side], foreM, handM);
    // The fingers: the forefinger by its own curl (the right one is on the
    // trigger), the rest by the hand's, each joint a little more than the
    // last; the thumb less. As modelled they are half closed.
    const f32 curls[5] = {h.trigger, h.curl, std::min(1.0f, h.curl + 0.04f), std::min(1.0f, h.curl + 0.08f),
                          h.curl * 0.6f};
    for (usize f = 0; f < 5; ++f) {
      const f32 extra = (curls[f] - 0.25f) * (f == 4 ? 0.9f : 1.9f);
      for (usize j = 0; j < 3; ++j) {
        const i32 bone = arms.fingers[side][f][j];
        if (bone < 0) continue;
        engine::NodeTransform& t = pose[static_cast<usize>(bone)];
        t.rotation = glm::normalize(t.rotation * glm::angleAxis(extra * (j == 0 ? 0.8f : 1.0f), glm::vec3(1.0f, 0.0f, 0.0f)));
      }
    }
  }
  const usize first = frame.meshes.size();
  arms.model->extract(place, frame, &pose);
  for (usize i = first; i < frame.meshes.size(); ++i) frame.meshes[i].castsShadow = false;  // nothing of the view model does
}

}  // namespace

void MissionScene::gunShot(const erebus::WeaponDef& weapon) {
  const erebus::GunShape shape = erebus::gunShape(weapon);
  const erebus::Kick k = erebus::kickOf(shape);
  const u32 seed = shotsFired_ * 2654435761u;
  const f32 side = random01(seed) * 2.0f - 1.0f, twist = random01(seed + 1u) * 2.0f - 1.0f;
  // Down the sights the kick is held tighter.
  const f32 held = 1.0f - aim_ * 0.45f;
  kick_.move.z += k.back * held;
  kick_.tilt.x += k.climb * held;
  kick_.tilt.y += k.wander * side * held;
  kick_.tilt.z += (k.roll + k.shake * 0.04f) * twist * held;
  kickVel_.tilt.x += k.climb * 6.0f * held;
  gunShake_ = std::min(1.0f, gunShake_ + k.shake);
  kickStiffness_ = k.stiffness;
  kickDamping_ = k.damping;
  sinceShot_ = 0.0f;
  shotInterval_ = weapon.fireInterval;
  // A swap still running snaps to the gun being fired.
  swapT_ = 10.0f;
  dryT_ = 10.0f;
  if (erebus::ejectsCasings(shape)) casingDue_ = erebus::casingDelay(shape, weapon.fireInterval);
  casingShell_ = shape == erebus::GunShape::Shotgun;
}

void MissionScene::updateGun(f32 dt) {
  gunClock_ += dt;
  sinceShot_ += dt;
  swapT_ += dt;
  dryT_ += dt;
  gunShake_ = std::max(0.0f, gunShake_ - dt * 6.0f);
  // The kick's spring: pulled home, slowed by its damping.
  const auto spring = [&](glm::vec3& x, glm::vec3& vel) {
    const glm::vec3 acc = -x * kickStiffness_ - vel * kickDamping_;
    vel += acc * dt;
    x += vel * dt;
  };
  spring(kick_.move, kickVel_.move);
  spring(kick_.tilt, kickVel_.tilt);

  const erebus::Operative& me = world_->operative(local_);
  const erebus::Weapon* w = me.weapon();
  const erebus::WeaponDef* def = w != nullptr ? w->def : nullptr;
  // The swap: the gun in hand changed under us.
  if (def != heldDef_) {
    if (heldDef_ != nullptr && def != nullptr && me.up()) {
      swapFrom_ = heldDef_;
      swapT_ = 0.0f;
      sfx(erebus::Sfx::WeaponSwap, 0.6f);
    }
    heldDef_ = def;
    reloadSeen_ = false;
  }
  // An empty gun's click.
  // (DryFire arrives as an event: handleEvents sets dryT_.)

  // The sprint: past a walk, on the ground, not aiming, reloading or
  // shooting.
  {
    const f32 planar = me.motor.planarSpeed();
    const f32 fast = std::clamp((planar - erebus::movement::kWalkSpeed * 1.08f) /
                                    (erebus::movement::kSprintSpeed - erebus::movement::kWalkSpeed * 1.08f) * 1.6f,
                                0.0f, 1.0f);
    const bool can = me.motor.grounded() && !me.motor.sliding() && !me.motor.crouching() && aim_ < 0.2f &&
                     sinceShot_ > 0.35f && (w == nullptr || !w->reloading);
    const f32 want = can ? fast : 0.0f;
    sprint_ += (want - sprint_) * std::min(1.0f, dt * (want > sprint_ ? 7.0f : 11.0f));
  }

  // The reload's beats: what it is loading, and its sounds on time.
  if (w != nullptr && def != nullptr) {
    if (w->reloading && !reloadSeen_) {
      reloadRounds_ = std::max(1, std::min(w->magSize - w->ammoInMag, w->reserveAmmo));
      reloadEmpty_ = w->ammoInMag <= 0;
      reloadSeatHeard_ = false;
      reloadRoundsHeard_ = 0;
    }
    reloadSeen_ = w->reloading;
    if (w->reloading && w->reloadTime > 0.0f) {
      const erebus::GunShape shape = erebus::gunShape(*def);
      const f32 t = 1.0f - std::clamp(w->reloadT / w->reloadTime, 0.0f, 1.0f);
      if (erebus::loadsSingly(shape)) {
        const erebus::ReloadPose p = erebus::reloadPose(shape, t, reloadRounds_, reloadEmpty_);
        if (p.roundsIn > reloadRoundsHeard_) {
          reloadRoundsHeard_ = p.roundsIn;
          sfx(erebus::Sfx::ReloadIn, 0.45f, 1.25f + 0.03f * static_cast<f32>(reloadRoundsHeard_));
        }
      } else if (!reloadSeatHeard_ && t >= erebus::reloadBeats(shape, reloadRounds_).in) {
        reloadSeatHeard_ = true;
        sfx(erebus::Sfx::ReloadIn, shape == erebus::GunShape::Carbine ? 0.35f : 0.75f);
      }
    }
  }

  // The spent cases: one leaves the port on its beat after a shot, tumbles
  // out to the right and falls.
  if (casingDue_ >= 0.0f) {
    casingDue_ -= dt;
    if (casingDue_ < 0.0f && gunDrawn_) {
      const u32 seed = shotsFired_ * 747796405u;
      const glm::vec3 throwOut = lastGun_.gunRight * (1.1f + 0.4f * random01(seed)) +
                                 lastGun_.gunUp * (0.9f + 0.4f * random01(seed + 1u)) +
                                 lastGun_.gunBack * (0.25f * random01(seed + 2u));
      casings_.push_back({.pos = lastGun_.port,
                          .vel = throwOut * lastGun_.scale + me.motor.velocity(),
                          .axis = lastGun_.gunBack,
                          .spin = 18.0f + 10.0f * random01(seed + 3u),
                          .life = kCasingSeconds,
                          .size = lastGun_.scale * (casingShell_ ? 1.6f : 1.0f),
                          .shell = casingShell_});
      casingDue_ = -1.0f;
    }
  }
  for (Casing& c : casings_) {
    c.vel.y -= 7.5f * dt;
    c.pos += c.vel * dt;
    c.angle += c.spin * dt;
    c.life -= dt;
  }
  std::erase_if(casings_, [](const Casing& c) { return c.life <= 0.0f; });
  if (casings_.size() > 24) casings_.erase(casings_.begin());
}

void MissionScene::extractGun(render::FrameData& frame, const engine::CameraPose& pose) {
  gunDrawn_ = false;
  const erebus::Operative& me = world_->operative(local_);
  // The gun in your hands (not in a cutscene, not on the ground, not
  // through a scope, which is all you see then, and not aboard a station,
  // where nobody walks round armed).
  if (world_->site().station || cutscene_.active() || !me.up() || scoped() || me.weapon() == nullptr ||
      me.weapon()->def == nullptr || me.phase.active() || phaseView_ > 0.0f || me.breach.handsBusy() ||
      breachLower_ > 0.0f || me.aegis.handsBusy() || aegisView_ > 0.0f) {
    return;
  }
  const erebus::Weapon& gun = *me.weapon();
  // Mid-swap the old gun is still going down.
  const erebus::WeaponDef* def = gun.def;
  const bool holstering = swapFrom_ != nullptr && swapT_ < erebus::holsterSeconds(erebus::gunShape(*swapFrom_));
  if (holstering) def = swapFrom_;
  const erebus::GunShape shape = erebus::gunShape(*def);

  ViewModelPose vm;
  vm.eye = pose.position;
  vm.forward = pose.forward();
  vm.right = glm::normalize(glm::cross(vm.forward, glm::vec3(0.0f, 1.0f, 0.0f)));
  vm.up = glm::cross(vm.right, vm.forward);
  vm.aim = aim_;
  vm.bob = bobT_;
  const glm::vec3 v = me.motor.velocity();
  vm.bobAmount = glm::length(glm::vec2(v.x, v.z)) / 6.0f * (1.0f - sprint_);
  vm.sway = sway_;
  vm.muzzleFlash = holstering ? 0.0f : muzzle_;
  vm.primed = gun.primed;
  vm.time = gunClock_;
  vm.motion = kick_;
  vm.motion += erebus::sprintPose(shape, sprint_, bobT_);
  if (holstering) {
    vm.motion += erebus::holsterPose(shape, swapT_ / erebus::holsterSeconds(shape));
  } else {
    if (swapFrom_ != nullptr) {
      const f32 into = swapT_ - erebus::holsterSeconds(erebus::gunShape(*swapFrom_));
      const f32 t = into / erebus::drawSeconds(shape);
      if (t < 1.0f) vm.motion += erebus::drawPose(shape, t);
      else swapFrom_ = nullptr;
    }
    if (dryT_ < erebus::kDryFireSeconds) {
      const erebus::DryPose d = erebus::dryPose(shape, dryT_ / erebus::kDryFireSeconds);
      vm.motion += d.gun;
      vm.trigger = d.trigger;
    }
    vm.ammo = gun.ammoInMag;
    vm.reloading = gun.reloading && gun.reloadTime > 0.0f;
    if (vm.reloading) {
      const f32 t = 1.0f - std::clamp(gun.reloadT / gun.reloadTime, 0.0f, 1.0f);
      vm.reload = erebus::reloadPose(shape, t, reloadRounds_, reloadEmpty_);
    }
    vm.cycle = erebus::cyclePose(shape, sinceShot_, shotInterval_);
  }
  if (holstering) vm.cycle = erebus::cyclePose(shape, -1.0f, 1.0f);
  // The gun as a 3D model where its shape has one (GunModels.h), and the
  // arms model with it; until they load (or with none made), the boxes.
  const ArmsModel* armsModel = guns_ != nullptr ? guns_->arms() : nullptr;
  vm.model = guns_ != nullptr ? guns_->gun(shape, def->maker) : nullptr;
  ViewModelOut out;
  appendViewModel(frame.meshes, viewModel_, *def, vm, &out);
  if (out.modelUsed) {
    const usize first = frame.meshes.size();
    vm.model->model->extract(out.modelTransform, frame, &out.modelPose);
    for (usize i = first; i < frame.meshes.size(); ++i) frame.meshes[i].castsShadow = false;
  }
  lastGun_ = out;
  gunDrawn_ = true;

  // The arms.
  const glm::vec3 f = pose.forward();
  const glm::vec3 r = glm::normalize(glm::cross(f, glm::vec3(0.0f, 1.0f, 0.0f)));
  const ViewFrame view{.eye = pose.position, .r = r, .u = glm::cross(r, f), .f = f};
  const Shapes s{.frame = frame, .unit = viewModel_, .box = unitBox_};
  const glm::vec3 seam = glm::mix(out.accent, glm::vec3(0.6f, 0.8f, 1.0f), 0.5f);
  if (out.modelUsed && armsModel != nullptr) {
    drawModelArms(frame, *armsModel, out, view);
  } else {
    drawGunArm(s, out.right, true, view, out.handScale, seam);
    drawGunArm(s, out.left, false, view, out.handScale, seam);
  }

  // The spent cases in the air.
  render::Material brass{.type = render::MaterialType::Armour,
                         .baseColourFactor = glm::vec4(0.8f, 0.6f, 0.27f, 1.0f),
                         .metallicFactor = 1.0f,
                         .roughnessFactor = 0.28f};
  render::Material hull{.type = render::MaterialType::Textured,
                        .baseColourFactor = glm::vec4(0.6f, 0.07f, 0.05f, 1.0f),
                        .metallicFactor = 0.0f,
                        .roughnessFactor = 0.5f};
  for (const Casing& c : casings_) {
    const glm::vec3 spinAxis = glm::normalize(glm::cross(c.axis, glm::vec3(0.0f, 1.0f, 0.0f)) + glm::vec3(0.0f, 0.001f, 0.0f));
    glm::mat4 t = glm::translate(glm::mat4(1.0f), c.pos);
    t = glm::rotate(t, c.angle, spinAxis);
    // Lined up along the bore it came out of, before the tumble.
    const glm::vec3 a = c.axis;
    const glm::vec3 any = std::fabs(a.y) < 0.9f ? glm::vec3(0.0f, 1.0f, 0.0f) : glm::vec3(1.0f, 0.0f, 0.0f);
    const glm::vec3 x = glm::normalize(glm::cross(any, a));
    const glm::vec3 z = glm::cross(x, a);
    glm::mat4 orient(1.0f);
    orient[0] = glm::vec4(x, 0.0f);
    orient[1] = glm::vec4(a, 0.0f);
    orient[2] = glm::vec4(z, 0.0f);
    const f32 len = (c.shell ? 0.05f : 0.022f) * c.size;
    const f32 wide = (c.shell ? 0.02f : 0.009f) * c.size;
    frame.meshes.push_back({.mesh = viewModel_.cylinder, .material = c.shell ? hull : brass,
                            .transform = t * orient * glm::scale(glm::mat4(1.0f), glm::vec3(wide, len, wide)),
                            .castsShadow = false});
    if (c.shell) {
      frame.meshes.push_back({.mesh = viewModel_.cylinder, .material = brass,
                              .transform = t * orient * glm::translate(glm::mat4(1.0f), glm::vec3(0.0f, -len * 0.45f, 0.0f)) *
                                           glm::scale(glm::mat4(1.0f), glm::vec3(wide * 1.05f, len * 0.25f, wide * 1.05f)),
                              .castsShadow = false});
    }
  }
}

}  // namespace playground::app

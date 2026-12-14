#pragma once
// =============================================================================
//  playground/game/Prediction.h — moving the local player with no lag.
//
//  CLIENT-SIDE PREDICTION: each tick the client applies its own input at
//  once (the server's own rule) instead of waiting a round trip for the
//  server to say where it is. It remembers what it did in a ring:
//  { input sequence number, the input, the state after it }.
//
//  RECONCILIATION: each snapshot says "I have applied your inputs up to
//  number A, and that left you at P". The client looks up what it predicted
//  for input A:
//    - the same (within epsilon): the prediction was right; forget A and
//      everything before it;
//    - different (an input was lost, capped, or the world disagreed): the
//      server wins. Take P as the state after A, then REPLAY every input
//      after A on top of it, so the player stays where its newer inputs
//      put it, now on the server's footing.
//
//  THE RING is fixed-size (kCapacity, 2 s at 120 Hz). With a huge ping the
//  client can get further ahead of the server than that: the oldest entry
//  is overwritten (counted in overflows). If the server then acknowledges
//  an input the ring no longer holds, the client cannot compare, so it
//  takes the server's state and replays what it still has. Nothing reads
//  outside the ring, whatever the numbers.
//
//  ANY GAME: BasicPrediction<State, Input> works for any state and input,
//  given the rule (step: the state after one input) and a measure of how
//  far apart two states are (distance). Prediction is the 2D playfield's
//  (stepPlayer, positions); Erebus Cradle's co-op predicts a Jolt body and
//  its motor with the same class (erebus/Coop.h).
// =============================================================================

#include "playground/core/Types.h"
#include "playground/game/Protocol.h"
#include "playground/game/Simulation.h"

#include <algorithm>
#include <array>
#include <functional>
#include <utility>
#include <vector>

namespace playground::game {

struct PredictionStats {
  u64 predicted = 0;
  u64 confirmed = 0;    // acknowledgements that matched
  u64 corrections = 0;  // acknowledgements that did not: rewound and replayed
  u64 replayed = 0;     // inputs re-applied during corrections
  u64 overflows = 0;    // ring entries overwritten before the server acknowledged them
  u64 stale = 0;        // acknowledgements older than one already handled: ignored
};

template <class State, class Input>
class BasicPrediction {
 public:
  using Step = std::function<State(const State&, const Input&)>;
  using Distance = std::function<f32(const State&, const State&)>;

  static constexpr u32 kCapacity = 256;
  static constexpr f32 kDefaultEpsilon = 0.01f;  // world units; the server sends the exact position

  BasicPrediction(Step step, Distance distance) : step_(std::move(step)), distance_(std::move(distance)) {}

  // Starts over at `state`, with nothing predicted (after Welcome).
  void reset(const State& state) {
    ring_.fill({});
    current_ = state;
    newest_ = 0;
    acked_ = 0;
  }

  // Applies input number `seq` (one more than the last) and returns the new state.
  const State& predict(u32 seq, const Input& input) {
    Entry& slot = ring_[seq % kCapacity];
    if (slot.seq != 0 && slot.seq > acked_) ++stats_.overflows;  // still unacknowledged: lost from history
    current_ = step_(current_, input);
    slot = Entry{.seq = seq, .input = input, .state = current_};
    newest_ = seq;
    ++stats_.predicted;
    return current_;
  }

  // The server applied inputs up to `ackSeq`, which left it at `server`.
  // Returns true if that corrected the prediction.
  bool reconcile(u32 ackSeq, const State& server, f32 epsilon = kDefaultEpsilon) {
    if (ackSeq == 0 || ackSeq <= acked_) {  // nothing applied yet, or old news
      if (ackSeq != 0 && ackSeq < acked_) ++stats_.stale;
      return false;
    }
    if (ackSeq > newest_) {
      // The server has applied inputs this client never predicted (it was
      // reset, or the server is confused): its word is all there is.
      current_ = server;
      acked_ = ackSeq;
      newest_ = ackSeq;
      ring_.fill({});
      ++stats_.corrections;
      return true;
    }
    acked_ = ackSeq;
    const Entry* predicted = find(ackSeq);
    if (predicted != nullptr && distance_(predicted->state, server) <= epsilon) {
      ++stats_.confirmed;
      return false;
    }

    // Rewind to the server's state and replay every later input the ring
    // still holds. (If the ack's own entry was overwritten, the inputs
    // between it and the oldest held are gone: replay what is left.)
    State state = server;
    for (u32 seq = std::max(ackSeq + 1, oldestHeld()); seq <= newest_; ++seq) {
      Entry& entry = ring_[seq % kCapacity];
      if (entry.seq != seq) continue;
      state = step_(state, entry.input);
      entry.state = state;
      ++stats_.replayed;
    }
    current_ = state;
    ++stats_.corrections;
    return true;
  }

  [[nodiscard]] const State& current() const noexcept { return current_; }
  [[nodiscard]] u32 newestSeq() const noexcept { return newest_; }
  [[nodiscard]] u32 lastAcked() const noexcept { return acked_; }
  // Predicted but not yet acknowledged (what an Input packet should repeat).
  [[nodiscard]] u32 unacknowledged() const noexcept { return newest_ - acked_; }
  // The inputs `first..newestSeq()`, oldest first (from the oldest the ring still holds).
  [[nodiscard]] std::vector<Input> inputsSince(u32 first) const {
    std::vector<Input> inputs;
    for (u32 seq = std::max(first, oldestHeld()); seq <= newest_; ++seq) {
      const Entry* entry = find(seq);
      if (entry == nullptr) break;  // never: everything from oldestHeld() on is in the ring
      inputs.push_back(entry->input);
    }
    return inputs;
  }
  [[nodiscard]] const PredictionStats& stats() const noexcept { return stats_; }

 private:
  struct Entry {
    u32 seq = 0;  // 0: empty
    Input input{};
    State state{};  // after the input
  };
  [[nodiscard]] const Entry* find(u32 seq) const noexcept {
    const Entry& entry = ring_[seq % kCapacity];
    return seq != 0 && entry.seq == seq ? &entry : nullptr;
  }
  // The oldest input the ring can still hold.
  [[nodiscard]] u32 oldestHeld() const noexcept { return newest_ < kCapacity ? 1 : newest_ - kCapacity + 1; }

  Step step_;
  Distance distance_;
  std::array<Entry, kCapacity> ring_{};  // input `seq` lives at seq % kCapacity
  State current_{};
  u32 newest_ = 0;  // the last predicted input
  u32 acked_ = 0;   // the last acknowledged input
  PredictionStats stats_;
};

// The 2D playfield's: stepPlayer, compared by position.
class Prediction : public BasicPrediction<PlayerState, PlayerInput> {
 public:
  Prediction();
};

}  // namespace playground::game

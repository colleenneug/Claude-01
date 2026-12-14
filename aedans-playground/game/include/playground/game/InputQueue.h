#pragma once
// =============================================================================
//  playground/game/InputQueue.h — one client's inputs, waiting on the server.
//
//  Inputs arrive unreliably, several copies of each (every packet repeats
//  the last few), out of order, in bursts after a hiccup. The queue keeps
//  each sequence number once, in order, and forgets anything at or before
//  the last one applied.
//
//  RATE LIMIT (no speed hacks): a client is allowed ONE input per server
//  tick, on average. Each tick adds one token to a small bucket (at most
//  kBurst); applying an input costs one. So a client that fell behind may
//  catch up a few inputs at once, but a client sending inputs twice as fast
//  as the tick rate moves no faster: the extras pile up and, past
//  kMaxQueued, the oldest are thrown away (counted as dropped). The client
//  then sees the server's answer differ from its prediction and corrects.
//
//  A missing input (every copy of it lost) is skipped, not waited for:
//  inputs are applied in order, and the next one present goes next.
//
//  ANY GAME: BasicInputQueue<Input, Burst, MaxQueued> holds any input; a
//  `normalize` function (optional) turns what arrived into exactly what the
//  client predicted with (the 2D game rounds to the wire's precision).
//  Erebus Cradle's co-op uses a burst of 1: its players share one physics
//  step a tick, so a body takes at most one command per tick.
// =============================================================================

#include "playground/core/Types.h"
#include "playground/game/Protocol.h"

#include <algorithm>
#include <deque>
#include <functional>
#include <span>

namespace playground::game {

struct InputQueueStats {
  u64 received = 0;   // new inputs accepted
  u64 duplicate = 0;  // already queued, or already applied: ignored
  u64 applied = 0;
  u64 dropped = 0;    // thrown away because the queue was full (too many, too fast)
  u64 skipped = 0;    // sequence numbers that never arrived
};

template <class Input, u32 Burst, u32 MaxQueued>
class BasicInputQueue {
 public:
  static constexpr u32 kBurst = Burst;          // tokens: at most this many inputs in one tick
  static constexpr u32 kMaxQueued = MaxQueued;  // more is a client too far ahead (or cheating)
  using Normalize = Input (*)(const Input&);

  BasicInputQueue() noexcept = default;
  explicit BasicInputQueue(Normalize normalize) noexcept : normalize_(normalize) {}

  // Inputs `newestSeq - inputs.size() + 1 .. newestSeq`, oldest first.
  void receive(u32 newestSeq, std::span<const Input> inputs) {
    if (inputs.empty() || newestSeq < inputs.size()) return;  // sequence numbers start at 1
    u32 seq = newestSeq - static_cast<u32>(inputs.size()) + 1;
    for (const Input& input : inputs) {
      const u32 thisSeq = seq++;
      if (thisSeq <= lastApplied_) {
        ++stats_.duplicate;
        continue;
      }
      // Sorted insert; most arrive in order, so this is nearly always at the back.
      const auto at = std::lower_bound(queue_.begin(), queue_.end(), thisSeq,
                                       [](const Entry& e, u32 s) { return e.seq < s; });
      if (at != queue_.end() && at->seq == thisSeq) {
        ++stats_.duplicate;
        continue;
      }
      queue_.insert(at, Entry{.seq = thisSeq, .input = normalize_ != nullptr ? normalize_(input) : input});
      ++stats_.received;
    }
    // Too far ahead: drop the oldest. Applying them later would only add lag
    // (or, for a cheater, speed).
    while (queue_.size() > kMaxQueued) {
      lastApplied_ = std::max(lastApplied_, queue_.front().seq);  // never accept it (or older) again
      queue_.pop_front();
      ++stats_.dropped;
    }
  }

  // One server tick: refills the bucket, then applies queued inputs in
  // order while tokens last. `apply(seq, input)` is called for each.
  // Returns how many were applied.
  u32 tick(const std::function<void(u32 seq, const Input& input)>& apply) {
    tokens_ = std::min(tokens_ + 1, kBurst);
    u32 applied = 0;
    while (tokens_ > 0 && !queue_.empty()) {
      const Entry next = queue_.front();
      queue_.pop_front();
      stats_.skipped += next.seq - lastApplied_ - 1;  // every copy of these was lost
      apply(next.seq, next.input);
      lastApplied_ = next.seq;
      --tokens_;
      ++applied;
      ++stats_.applied;
    }
    return applied;
  }

  [[nodiscard]] u32 lastApplied() const noexcept { return lastApplied_; }
  [[nodiscard]] usize queued() const noexcept { return queue_.size(); }
  [[nodiscard]] const InputQueueStats& stats() const noexcept { return stats_; }

 private:
  struct Entry {
    u32 seq = 0;
    Input input{};
  };
  Normalize normalize_ = nullptr;
  std::deque<Entry> queue_;  // sorted by seq, each once, all > lastApplied_
  u32 lastApplied_ = 0;
  u32 tokens_ = kBurst;
  InputQueueStats stats_;
};

// The 2D playfield's: up to 3 inputs a tick, 100 ms queued at most, each
// rounded as the wire rounds it (protocol::quantize).
class InputQueue : public BasicInputQueue<PlayerInput, 3, 12> {
 public:
  InputQueue() noexcept : BasicInputQueue(protocol::quantize) {}
};

}  // namespace playground::game

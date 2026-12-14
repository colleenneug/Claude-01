#!/bin/sh
# =============================================================================
#  End-to-end Erebus Cradle co-op: the real program, three processes, with
#  NO display at all.
#
#  1. starts the co-op server (`--server --scene erebus --port 0`: any free
#     port, read back from its log) with DISPLAY and WAYLAND_DISPLAY removed;
#  2. starts TWO headless bots against it at once (`--connect 127.0.0.1:PORT
#     --scene erebus --headless`), each over a slightly bad simulated network
#     (20 ms latency, 2% loss). Each joins at the Kourou hideout, walks to
#     THE PAD and asks for Mission 1; the server takes both into it; both
#     play it (shooting what they see on their own replica, predicting their
#     own movement) until the street is clear; the server brings both back
#     to the hideout; each stands a second, reports and leaves;
#  3. sends the server Ctrl+C (SIGINT) and waits for it;
#  then checks:
#    - all three exited 0 (a bot exits 0 only if its mission was completed);
#    - each bot saw the mission COMPLETE, read no malformed packet, and ended
#      exactly where the server has it (prediction error 0.0000 m);
#    - between them the bots killed all 12 Cybers of Mission 1;
#    - the server saw both join (two slots), the launch from THE PAD, the
#      mission completed, everyone back at the hideout, both leave, and
#      never touched GLFW or Vulkan.
#
#  Usage: erebus_coop.sh <playground_app> <log prefix>
# =============================================================================
APP="$1"; LOG="$2"
unset DISPLAY WAYLAND_DISPLAY
rm -f "$LOG.server.log" "$LOG.a.log" "$LOG.b.log"

"$APP" --server --scene erebus --port 0 --log-file "$LOG.server.log" >"$LOG.server.out" 2>&1 &
server=$!
for t in $(seq 1 80); do grep -q 'entering co-op server loop' "$LOG.server.log" 2>/dev/null && break; sleep 0.25; done
grep -q 'entering co-op server loop' "$LOG.server.log" || { echo "FAIL: the server did not start"; cat "$LOG.server.out"; kill $server; exit 1; }
port=$(sed -n 's/.*listening on UDP port \([0-9]*\).*/\1/p' "$LOG.server.log" | head -1)
echo "co-op server listening on port $port"

# 150 s of ticks at most each: a stuck bot fails instead of hanging the test.
"$APP" --connect "127.0.0.1:$port" --scene erebus --headless --frames 18000 --net-latency 20 --net-loss 2 \
  --log-file "$LOG.a.log" >"$LOG.a.out" 2>&1 &
botA=$!
"$APP" --connect "127.0.0.1:$port" --scene erebus --headless --frames 18000 --net-latency 20 --net-loss 2 \
  --log-file "$LOG.b.log" >"$LOG.b.out" 2>&1 &
botB=$!
wait $botA; codeA=$?
wait $botB; codeB=$?

kill -INT $server
wait $server; serverCode=$?

summaryA=$(grep 'co-op bot summary' "$LOG.a.log" | sed 's/.*co-op bot summary: //')
summaryB=$(grep 'co-op bot summary' "$LOG.b.log" | sed 's/.*co-op bot summary: //')
echo "bot A exit $codeA: $summaryA"
echo "bot B exit $codeB: $summaryB"
echo "server exit $serverCode: $(grep 'co-op server stopped' "$LOG.server.log" | sed 's/.*co-op server stopped/stopped/')"

[ "$codeA" -eq 0 ] || { echo "FAIL: bot A exited $codeA"; tail -20 "$LOG.a.log"; exit 1; }
[ "$codeB" -eq 0 ] || { echo "FAIL: bot B exited $codeB"; tail -20 "$LOG.b.log"; exit 1; }
[ "$serverCode" -eq 0 ] || { echo "FAIL: the server exited $serverCode"; tail -20 "$LOG.server.log"; exit 1; }
for s in "$summaryA" "$summaryB"; do
  echo "$s" | grep -q 'mission COMPLETE' || { echo "FAIL: a bot did not see the mission complete: $s"; exit 1; }
  echo "$s" | grep -q ', 0 malformed' || { echo "FAIL: a bot read malformed packets: $s"; exit 1; }
  echo "$s" | grep -q 'now 0.0000 m from the server' || { echo "FAIL: a bot's prediction did not end on the server's: $s"; exit 1; }
done
killsA=$(echo "$summaryA" | sed -n 's/.*, \([0-9]*\) kill(s)$/\1/p')
killsB=$(echo "$summaryB" | sed -n 's/.*, \([0-9]*\) kill(s)$/\1/p')
[ -n "$killsA" ] && [ -n "$killsB" ] && [ $((killsA + killsB)) -eq 12 ] || { echo "FAIL: kills $killsA + $killsB, expected 12"; exit 1; }
grep -q 'as slot 1' "$LOG.server.log" || { echo "FAIL: nobody joined as slot 1"; exit 1; }
grep -q 'as slot 2' "$LOG.server.log" || { echo "FAIL: nobody joined as slot 2"; exit 1; }
grep -q 'launches "tutorial_earth"' "$LOG.server.log" || { echo "FAIL: no launch from THE PAD"; exit 1; }
[ "$(grep -c 'to mission "tutorial_earth" copy' "$LOG.server.log")" -ge 2 ] || { echo "FAIL: the two never went to Mission 1"; exit 1; }
[ "$(grep -o 'to mission "tutorial_earth" copy [0-9]*' "$LOG.server.log" | sort -u | wc -l)" -eq 1 ] || { echo "FAIL: the two played different copies of Mission 1"; exit 1; }
grep -qE '"tutorial_earth" copy [0-9]+ complete' "$LOG.server.log" || { echo "FAIL: the server never saw Mission 1 complete"; exit 1; }
[ "$(grep -c 'to station "kourou" copy' "$LOG.server.log")" -ge 4 ] || { echo "FAIL: the two were not brought back to the hideout"; exit 1; }
grep -q '1 mission(s) completed, 0 failed' "$LOG.server.log" || { echo "FAIL: the server's count is off"; exit 1; }
grep -q '2 joined, 2 left, 0 rejected, 0 malformed' "$LOG.server.log" || { echo "FAIL: joins and leaves are off"; exit 1; }
grep -q 'co-op server stopping: interrupted' "$LOG.server.log" || { echo "FAIL: Ctrl+C did not stop the server"; exit 1; }
if grep -qiE 'GLFW|Vulkan|\[gpu' "$LOG.server.log"; then echo "FAIL: the server touched GLFW or Vulkan"; exit 1; fi
echo "PASS"

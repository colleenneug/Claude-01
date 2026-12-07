#!/bin/sh
# =============================================================================
#  End-to-end test of Erebus Cradle's WINDOWED co-op client.
#
#  1. starts the co-op server already in Mission 1 (`--server --scene erebus
#     --mission tutorial_earth --port 0`, no display);
#  2. a headless bot joins it and starts playing (the other half of the
#     squad, so the window has someone to draw and a fight to show);
#  3. runs the windowed game against it with a record of its own
#     (`--connect 127.0.0.1:PORT --scene erebus --slot 1 --save-dir DIR
#     --frames 300`): the record is picked, the game joins as that record's
#     operative and plays the server's Mission 1 for 300 frames, with Vulkan
#     validation on in debug builds;
#  4. stops the bot and the server with Ctrl+C;
#  then checks: the game exited 0 with a clean exit (no validation errors),
#  joined as slot 2 under the record's name, was put in Mission 1, drew a
#  place, and kept receiving snapshots; the server saw it join. If the bot
#  cleared the mission while the window was open (where drawing 300 frames
#  takes longer than the bot's ~30 s, as with a software GPU), the squad's
#  win was banked into OUR record: the save file says Mission 1 is completed.
#
#  Needs a display: exit code 77 (skipped) without one.
#  Usage: erebus_netgame.sh <playground_app> <log prefix>
# =============================================================================
APP="$1"; LOG="$2"
[ -n "$DISPLAY" ] || { echo "no display: skipped"; exit 77; }
rm -rf "$LOG.server.log" "$LOG.bot.log" "$LOG.client.log" "$LOG.saves"

env -u DISPLAY -u WAYLAND_DISPLAY "$APP" --server --scene erebus --mission tutorial_earth --port 0 \
  --log-file "$LOG.server.log" >"$LOG.server.out" 2>&1 &
server=$!
for t in $(seq 1 80); do grep -q 'entering co-op server loop' "$LOG.server.log" 2>/dev/null && break; sleep 0.25; done
grep -q 'entering co-op server loop' "$LOG.server.log" || { echo "FAIL: the server did not start"; cat "$LOG.server.out"; kill $server; exit 1; }
port=$(sed -n 's/.*listening on UDP port \([0-9]*\).*/\1/p' "$LOG.server.log" | head -1)

env -u DISPLAY -u WAYLAND_DISPLAY "$APP" --connect "127.0.0.1:$port" --scene erebus --headless \
  --log-file "$LOG.bot.log" >"$LOG.bot.out" 2>&1 &
bot=$!
for t in $(seq 1 80); do grep -q 'joined as slot 1' "$LOG.server.log" 2>/dev/null && break; sleep 0.25; done

# A record of our own, as the game saves them.
mkdir -p "$LOG.saves"
printf 'name = Tester\nclass = bulwark\nchits = 0\nxp = 0\nowned_weapon maul_12\nequipped_weapon = maul_12\n' \
  >"$LOG.saves/save1.dat"

${PLAYGROUND_APP_PRELOAD:+env LD_PRELOAD=$PLAYGROUND_APP_PRELOAD} "$APP" --connect "127.0.0.1:$port" --scene erebus \
  --slot 1 --save-dir "$LOG.saves" --frames 300 --log-file "$LOG.client.log" >"$LOG.client.out" 2>&1
client=$?
kill -INT $bot 2>/dev/null
wait $bot
kill -INT $server
wait $server; serverCode=$?

if grep -qE 'DISPLAY environment variable is missing|Failed to open display' "$LOG.client.log"; then
  echo "no usable display: skipped"; exit 77
fi
summary=$(grep 'erebus co-op:' "$LOG.client.log" | sed 's/.*erebus co-op: //')
echo "client exit $client; server exit $serverCode; client: $summary"
[ "$client" -eq 0 ] || { echo "FAIL: the game exited $client"; tail -20 "$LOG.client.log"; exit 1; }
[ "$serverCode" -eq 0 ] || { echo "FAIL: the server exited $serverCode"; tail -20 "$LOG.server.log"; exit 1; }
grep -q 'co-op: welcomed as slot 2' "$LOG.client.log" || { echo "FAIL: not welcomed as slot 2"; exit 1; }
grep -q 'the server moved everyone to the mission "tutorial_earth"' "$LOG.client.log" || { echo "FAIL: not put in Mission 1"; exit 1; }
grep -qE 'mission scene: (tutorial_earth|station_kourou) ran' "$LOG.client.log" || { echo "FAIL: no place was drawn"; exit 1; }
if grep -q 'mission "tutorial_earth" complete: ' "$LOG.client.log"; then
  grep -q '^completed tutorial_earth' "$LOG.saves/save1.dat" || { echo "FAIL: the squad's win was not saved in the record"; exit 1; }
  echo "the squad cleared Mission 1 while the window was open: banked into the record"
fi
snapshots=$(echo "$summary" | sed -n 's/.*, \([0-9]*\) snapshots.*/\1/p')
[ -n "$snapshots" ] && [ "$snapshots" -ge 50 ] || { echo "FAIL: $snapshots snapshots, expected at least 50"; exit 1; }
grep -q 'clean exit' "$LOG.client.log" || { echo "FAIL: no clean exit"; exit 1; }
grep -q '"Tester" joined as slot 2' "$LOG.server.log" || { echo "FAIL: the server did not see the record join"; exit 1; }
echo "PASS"

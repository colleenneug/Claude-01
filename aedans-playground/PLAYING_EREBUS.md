# Playing Erebus Cradle on Aedan's Playground

## 1. Get it (once)

In a terminal (PowerShell is fine), in the folder where the repository is
(yours is `C:\vcpkg\Claude-01`):

```
git fetch origin
git checkout claude/scifi-game-classes-c2ljc6
git pull
```

## 2. Build it and play: just double-click

You need Visual Studio with C++ (any version: 2019, 2022 or 2026, with
"Desktop development with C++"), the Vulkan SDK and vcpkg in `C:\vcpkg` (you
have these from building the original game).

Double-click **`play_erebus.bat`** in the `aedans-playground` folder. The
first time, it builds the game by itself (20 to 40 minutes; leave the window
open), then the game starts. After that, a double-click just starts it.

**A button on your desktop:** right-click `play_erebus.bat`, choose
**Show more options**, then **Send to** and **Desktop (create shortcut)**.

**Getting a newer version later:** run `play_erebus.bat update` (it gets the
newest version, rebuilds, and starts the game).

## 3. Play

Double-click **`play_erebus.bat`** (or its desktop shortcut).

Or from a terminal:

```
.\build\windows-vs\app\Release\playground_app.exe --scene erebus
```

- **Online with friends on the same network:** `play_erebus.bat online`
  (or press **O** on the save-slot screen before picking a slot). The game
  looks for a game on your network; if there is none, it hosts one, and the
  next player finds it.
- **A server with no window:** `play_erebus.bat server`. Players then join
  with `--scene erebus --connect THE-SERVER'S-IP`. More than one server:
  add `--peer OTHER-IP:27015` to a server and it sends players on when full.
- **Slow computer?** Press **F9** in a mission to change the graphics
  quality (LOW / MEDIUM / HIGH), or change it on the **SETTINGS** tab, or
  start with `--quality low`. The game remembers what you pick.
- **The first screen has three tabs** (press **Tab**): **RECORDS** (your save
  slots), **CHARACTER** (your armour, paint and visor colour, with your
  Strider turning beside them) and **SETTINGS** (graphics, model detail,
  mouse speed, invert look, volume, and every key: pick a key, press
  **Enter**, then press the new key).

## 4. Keys

| Where | Keys |
|---|---|
| Menus | arrows and **Enter**, **Escape** back, **Tab** switches tabs |
| On foot | **W A S D** move, mouse looks, **click** shoots, **right mouse** aims (snipers zoom), **R** reload, **1 / 2** guns, **Space** jump, **Shift** sprint, **Ctrl** crouch / slide, **Q** ability, **E** use / talk (all can be changed on the SETTINGS tab) |
| Anywhere in play | **Escape** opens the menu: resume, settings, leave the mission, switch character, quit. Alone, the game waits while it is open; radar top right in a mission |
| In space | **W / S** thrust and brake, **A / D** strafe, **Space / Ctrl** up and down, **Shift** boost, mouse steers, **E** dock or land |
| Online | **F2** social screen: **F** friend, **I** invite to squad, **A** accept, **J** join them, **L** leave squad |

## 5. If something goes wrong

- *"cannot find Vulkan"*: install the Vulkan SDK and restart the terminal.
- *The game says a mission would not load*: send the log (the black window
  text) to the next session.
- Saves are in `build\windows-vs\app\Release\saves` (three slots,
  `account.dat` with your gamer tag and friends, and `settings.cfg` with your
  settings and keys: delete it to go back to the defaults).

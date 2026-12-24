# Radical Heights Host

Radical Heights was a 2018 battle royale from Boss Key Productions. The studio closed and the servers went dark.
This mod makes it playable again: **your own PC hosts the match, friends can join you, and bots fill every empty seat.**

![Mid-jump next to a second player](docs/images/jump.png)

## What works

- Full matches, from the drop to one winner, with the game's real results screen
- Bots that loot, shoot, reload, run from closing zones and have names
- A second player joining: walking, looting, shooting, reloading, dying and jumping all match on both screens
- Closing zones and zone damage
- The next match starts by itself, and joined players reconnect
- **Jumping.** The game shipped with it switched off; this turns it back on (Space)

| | |
|---|---|
| ![Dropping in](docs/images/drop.png) Dropping in | ![Loot](docs/images/loot.png) Finding a gun |
| ![Kill](docs/images/kill.png) Taking out a bot | ![Second player](docs/images/two-players.png) Two real players in one match |
| ![Joined player](docs/images/joined-player.png) The joined player's screen | ![Closed zone](docs/images/closed-zone.png) A closed zone (solid pink: get out) |
| ![Results](docs/images/results.png) Results screen | ![Launcher](docs/images/launcher.png) The launcher |

(Player names are covered in the screenshots.)

## What has and hasn't been tested

Tested with two copies of the game on **one** PC, driven by scripts.

Not tested: a second PC, play over the internet, more than two real players, a controller,
or this setup guide on a fresh PC.

## Known problems

- You can only carry one looted gun, and you get it by standing on a loot spot
- "Exit to lobby" hangs, because there is no lobby. Wait about 25 seconds for the next match
- "You were killed by" always shows the same placeholder name, and rank always shows "/100"
- Friends can only join while the lobby timer is running
- Everyone needs the same version of the mod

## Setup

You need your own copy of the game. **No game files are included here.** The mod only fits the last Steam build
(engine 4.13.2, changelist 202793). You also need the [.NET 8 SDK](https://dotnet.microsoft.com/download).

`RNR` below means the game folder, usually `C:\Program Files (x86)\Steam\steamapps\common\RNR`.

1. Copy `server` into the game folder and rename it, so you have `RNR\RNRServer`.
2. Copy `dist\RadicalHost` into the game folder, so you have `RNR\RadicalHost`.
3. In `RNR\RNRServer`, run `run.bat --certs-only`. This builds the login server and makes certificates just for your PC.
4. In PowerShell **as administrator**, in the same folder:
   `powershell -ExecutionPolicy Bypass -File setup.ps1`
5. Back up `RNR\ShooterGame\Config\DefaultEngine.ini`, then set
   `GameDefaultMap=/Game/Maps/WorldMap/worldmap` in it.
6. Run `RNR\RadicalHost\RadicalHost.exe` and click **Host a match**.

**What step 4 changes on your PC:** it makes Windows trust the certificate from step 3, adds it to the game's own trust
list, and points the dead game servers' addresses at your PC in the hosts file. `setup.ps1 -Remove` undoes all of it.
Never share your `certs` folder: it holds a private key your PC trusts.

**If it stalls while starting:** the game also checks a list of Amazon server addresses. The PC this was made on had those
(`ec2`, `dynamodb` and `sdb` addresses under `amazonaws.com`) pointed at `127.0.0.1` by hand in the hosts file, and the login
server answers them. `setup.ps1` does not add them, and it isn't known whether they are needed. Pointing them at your
own PC breaks real AWS tools there until you remove the lines.

## Playing with friends

The host clicks **Host a match** and shares the address the launcher shows. Friends type it in and click **Join** while the
lobby timer is running. Outside your home network, use something like Tailscale, or forward UDP port 7777.

Settings such as player count, bot accuracy and zone speed are in the launcher and in `rhhost.ini`.

## How it works

The released game had its server code partly removed. `rhmod.dll` is loaded into the running game and fills the gaps in
memory: it opens a port, sends the world to joined players, scores shots, hands out loot, runs the zones and decides the
winner. The game's program file is never changed.

| Folder | What it is |
|---|---|
| `mod/` | The mod (C++) |
| `launcher/` | Host/join window (C#) |
| `server/` | Offline login server that stands in for the dead one (C#) |
| `tools/` | Rough test and research scripts (Python). Kept as they were used; paths may need editing |
| `dist/` | Ready-built launcher and mod |

## Building

- Mod: `mod\build.bat core` makes `core.dll`; rename it to `rhmod.dll`. Edit the Visual Studio path in `build.bat` if yours differs.
- Launcher: `dotnet build -c Release` in `launcher`

## Notes

This is an unofficial fan project, not connected to Boss Key Productions. Radical Heights belongs to its owners.
Some antivirus programs dislike any tool that loads a DLL into a game; the full source is here to check.

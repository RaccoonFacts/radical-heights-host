# Radical Heights Revival: play Radical Heights again, with bots or friends

**Radical Heights** was the 80s-themed battle royale from Boss Key Productions. The studio closed in 2018 and the servers
were shut down. This free mod brings it back: **your own PC hosts the match, friends can join, and bots fill every empty seat.**
No server, no account, no login. The program it installs is called "Radical Heights Host".

### [⬇ Download the installer](https://github.com/RaccoonFacts/radical-heights-revival/releases/latest/download/RadicalHeightsHost-Setup.exe)

![Mid-jump next to a second player](docs/images/jump.png)

## Play in 3 steps

1. **Download** [RadicalHeightsHost-Setup.exe](https://github.com/RaccoonFacts/radical-heights-revival/releases/latest/download/RadicalHeightsHost-Setup.exe) and open it.
2. Press **INSTALL**. It looks for the game in your Steam folders. If it can't find it, press Browse.
3. Press **PLAY**, then **HOST A MATCH**.

You need Windows 10 or 11 and **your own copy of the game already on your PC**. No game files are included here, and
please don't ask for them. Steam doesn't have to be running.

Windows may say "Windows protected your PC", because the installer isn't signed. If you're happy to go on, press
**More info**, then **Run anyway**. All the source code is on this page if you'd rather check it or build it yourself.

| The installer | The launcher |
|---|---|
| ![Installer](docs/images/installer.png) | ![Launcher](docs/images/launcher.png) |

## Controls

| Key | What it does |
|---|---|
| Space | Jump (stand up first) |
| 1, 2, 3 | Your three guns |
| X | Fists |
| Stand on a present box or vending machine | Get a random gun |

Solid pink ground is a closed zone. It hurts. Get out.

## Play with friends

1. Everyone installs the same version.
2. One person presses **HOST A MATCH** and shares the address the launcher shows.
3. The others type it in and press **JOIN**.

- You can join while the host is waiting, and for the first 2 minutes of the match. Later than that, you watch until the next one.
- **Not in the same house?** Put [Tailscale](https://tailscale.com) (free) on every PC and use the Tailscale address, or forward UDP port 7777 on the host's router.
- If Windows asks the host about the firewall, press **Allow**.

## What works

- Full matches, from the drop to one winner, with the game's real results screen
- Bots with names that loot, shoot, reload and run from closing zones
- Closing zones and zone damage
- Three guns at once, and jumping, which the game shipped with switched off
- Picking your own player name
- The next match starts by itself, and friends come along

| | |
|---|---|
| ![Dropping in](docs/images/drop.png) Dropping in | ![Three guns](docs/images/three-guns.png) Carrying three guns |
| ![Kill](docs/images/kill.png) Taking out a bot | ![Second player](docs/images/two-players.png) Two real players in one match |
| ![Joined player](docs/images/joined-player.png) The joined player's screen | ![Closed zone](docs/images/closed-zone.png) A closed zone |
| ![Knocked out](docs/images/results.png) Knocked out | ![Loot](docs/images/loot.png) Finding a gun |

## Questions

**Does it change my game?** No. It adds one folder, `RadicalHost`, next to the game. The mod is loaded into memory each time
you play and is gone when you close the game. Your normal game settings aren't touched either.

**How do I remove it?** Windows Settings > Apps > Radical Heights Host > Uninstall.

**My antivirus complains.** The launcher loads a DLL into the running game. That is how the mod works, and some antivirus
programs flag any tool that does it.

**It says I have a different build.** The mod only fits the last public build (Unreal Engine 4.13.2). It checks first and
starts nothing if yours is different.

**Does it contact the old servers?** The game's old server addresses are pointed at your own PC, so its usage reports go nowhere.

**Is this official?** No. It's a fan project for game preservation, not connected to Boss Key Productions. Radical Heights belongs to its owners.

## Not tested yet

Everything was tested with two copies of the game on **one** PC. These have not been tried: two separate PCs, play over the
internet, more than two real players, and a controller. The installer was tested on one PC, against a copy of the game with its
original settings. If you try any of these, [tell me how it went](https://github.com/RaccoonFacts/radical-heights-revival/issues).

Known gaps: gear slots 4 to 6 stay locked, and the Report button does nothing useful.

## For developers

The released game had its server code partly removed. `rhmod.dll` fills the gaps in memory: it opens a port, sends the world to
joined players, scores shots, hands out loot, runs the zones and decides the winner.

| Folder | What it is |
|---|---|
| `mod/` | The mod (C++) |
| `launcher/` | Installer and launcher in one program (C#, .NET Framework 4.8) |
| `server/` | Stand-in for the dead login server (C#). **Not needed to play**, kept for research |
| `tools/` | Rough test and research scripts (Python), kept as they were used |

To build it:

1. Run `mod\build.bat core`. Edit the Visual Studio path inside if yours differs.
2. Copy `mod\core.dll` to `launcher\rhmod.dll`.
3. Run `dotnet build -c Release` in `launcher`.

Settings the window doesn't show are in `RadicalHost\rhhost.ini`. If something breaks, look at `launcher.log` and `rhhost.log` in the same folder.

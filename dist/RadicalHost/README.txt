RADICAL HEIGHTS - HOST OR JOIN
==============================

PLAY
  1. Double-click RadicalHost.exe
  2. Click "Host a match". Wait about 20 seconds for the game to load.
  3. Bots fill every seat that a real player doesn't.
  A new match starts by itself about 25 seconds after one ends.
  To stop, close the game.

GOOD TO KNOW
  - Space (or A on a controller) jumps. Stand up first: no jumping while
    crouched. Friends need this same version of the mod to jump.
  - Stand on a loot spot (box or vending machine) to be given a random gun.
  - Solid pink ground = closed zone. It hurts. Get out.
  - Don't press "Exit to lobby". There is no lobby, it just sits on the
    loading picture. Wait for the next match instead.

FRIENDS
  - They open RadicalHost.exe on their PC, type your address, click Join.
  - They have to join while the lobby timer is running (raise "Lobby wait").
  - Not on your Wi-Fi? Use Tailscale on both PCs and give them your
    Tailscale address, or forward UDP port 7777 on your router.

SETTING UP A FRIEND'S PC (not tested yet)
  - They need a copy of this whole RNR game folder and the .NET 8
    "ASP.NET Core" and "Desktop" runtimes.
  - DELETE the RNRServer\certs folder from the copy you give them. It holds
    a private key that your PC trusts. Their PC should make its own:
        RNRServer\bin\Release\net8.0\RNRServer.exe --certs-only
  - Then run RNRServer\setup.ps1 once as administrator.

MORE SETTINGS: rhhost.ini     LOGS: launcher.log, rhhost.log
The game's own program file is never changed. The mod is loaded into memory
each time. To remove it, delete this RadicalHost folder.

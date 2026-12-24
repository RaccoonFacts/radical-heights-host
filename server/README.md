# RNR offline backend

> **You do not need this to play.** The mod works without a login server. This is kept for anyone researching the old backend.

A logging stub server for the dead Radical Heights backend. It terminates TLS on
443/80 for every `*.radicalheights.com` and `*.rnr.corp.bosskey.com` host, logs
every request the game makes, answers from editable files, and speaks just enough
XMPP-over-WebSocket to keep the frontend's Strophe client from blocking.

The point is discovery. You are not meant to guess the endpoint contract — run it,
let the game fail, and read `logs/unmatched.log`, which names the exact file to
create for each endpoint and shows the request body that came with it.

## Why this and not memory patching

- `RadicalHeights.exe` is Themida/WinLicense wrapped — 6 sections, no `.text`/`.rdata`,
  randomized RWX names (`neceqlwt`, `zchiflsz`). Runtime patches trip its integrity checks.
- `ShooterGame/Config/Certs/lawbreakers-ca.pem` is the game's libcurl trust store,
  in plain PEM, left over from LawBreakers. Appending a CA to it gets the game
  trusting a local server with no patching at all.
- `Selected character unavailable: game data not ready` is not a check to defeat.
  It is the honest result of an empty profile. Fill the profile and it goes away.

## Setup, once

```
run.bat --certs-only
```
Generates `certs/rnr-ca.pfx`, `certs/rnr-ca.pem` and `certs/rnr-leaf.pfx`.
RSA-2048 / SHA-256 deliberately: the game links OpenSSL 1.0.2, which will not
negotiate ECDSA reliably. The leaf carries a SAN for every hostname in
`DefaultEngine.ini` plus wildcards.

Then, in an **Administrator** PowerShell:
```
powershell -ExecutionPolicy Bypass -File setup.ps1
```
Which does three things:
1. installs the CA into `LocalMachine\Root` — this is what the CEF frontend checks
2. appends the CA to `ShooterGame/Config/Certs/lawbreakers-ca.pem` (backed up first)
   — this is what the game's own HTTP client checks
3. points all 60-odd backend hostnames at `127.0.0.1` in the hosts file, inside a
   marked block

All three are idempotent and all three come back out with `-Remove`.

## Running

```
run.bat
```
Leave it up, launch the game, watch the console. Options:

| flag | meaning |
|---|---|
| `--certs-only` | generate certificates and exit |
| `--any` | bind `0.0.0.0` instead of `127.0.0.1` |
| `--http <port>` | default 80 |
| `--https <port>` | default 443 |

`GET http://localhost/__rnr/status` reports uptime and lists the stub files it can see.

## The iteration loop

1. `run.bat`, launch the game, let it fail
2. open `logs/unmatched.log` — it names the file to create for each endpoint
3. create those files under `responses/`, starting from `responses/_templates/`
4. relaunch; no rebuild, no server restart needed

`responses/_README.txt` has the full naming rules. Short version: the request path,
lowercased, non-alphanumerics turned into underscores, optionally prefixed with the
verb, optionally inside a folder named for the host.

## What is already known

- `CharName` must be exactly `"Breacher"` — that is the C++ runtime identity check.
  Confirmed FName index `0x74`.
- `CustomizationName` is the cosmetic field and wants `"axel"`.
- The chat socket is `wss://chat.prod.radicalheights.com/websocket`. It needs
  `Sec-WebSocket-Protocol: xmpp` echoed on the 101 and a valid stream-open frame
  back, or Strophe hangs and takes the frontend with it. Both are handled.
- Engine is 4.13.2-0+BKP-STAGING, CL 202793. Relevant if you later go after the paks,
  which are unsigned — there is no `.sig` anywhere, so a `zzz_*_P.pak` override
  just works.

## Files

| file | role |
|---|---|
| `Program.cs` | Kestrel setup, request logging, response routing |
| `CertAuthority.cs` | CA + leaf generation |
| `KnownHosts.cs` | every backend hostname, for SANs and the hosts file |
| `Responses.cs` | filename resolution and the unmatched report |
| `XmppSession.cs` | XMPP-over-WebSocket responder |
| `Log.cs` | console + file logging |
| `setup.ps1` | CA install, PEM append, hosts entries. `-Remove` undoes it |
| `run.bat` | build and run |

## Notes

- Port 443 in use is the most common failure. `netstat -ano | findstr ":443"`.
  Usual suspects: IIS, the W3SVC service, Docker Desktop, VMware.
- Unknown endpoints answer `200 {}` on purpose — a resolved promise moves the
  frontend further than a rejected one, which is what those nine
  `a promise was rejected` warnings in `cef3-*.log` were.
- The server only ever writes inside its own folder, plus the two things
  `setup.ps1` touches, both backed up or marker-delimited.

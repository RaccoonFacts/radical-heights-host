responses/ - file-backed stubs, no rebuild needed
=================================================

Drop a file here and it is served on the very next request. Edit it while the
game is running; the change takes effect immediately.

Naming
------
For   POST https://login.prod.radicalheights.com/api/v1/login
the server looks for these, in order, and serves the first that exists:

  login.prod.radicalheights.com/post_api_v1_login.json
  login.prod.radicalheights.com/api_v1_login.json
  login/post_api_v1_login.json
  login/api_v1_login.json
  post_api_v1_login.json
  api_v1_login.json

So: the request path, lowercased, with every non-alphanumeric character turned
into an underscore, optionally prefixed with the lowercase HTTP verb, optionally
inside a folder named after the host or just its first label.

.json, .xml and .txt all work. The Content-Type is set from the extension.

Wildcards, for paths with a variable part
-----------------------------------------
Some paths carry an id, so the exact filename would stop matching the moment
that id changes. Replace the variable part with a {name} token:

  get_stats_v1_get_player_stats_{steamid}.json     matches any Steam ID
  get_commerce_v1_open_crate_{*}.json              matches anything at all

  {name}  one path segment  - any run of characters with no underscore in it
  {*}     anything          - spans underscores, so it crosses path segments

The word inside the braces is yours to choose; it is only there to remind you
what varies. Braces, not an asterisk, because Windows will not let you put a
'*' in a filename.

Exact names always win. Patterns are tried only after every exact name has
missed, so adding a pattern can never break a stub you already have. When two
patterns both match, the more specific one wins: fewest wildcards first, then
the longest name.

You never have to guess the name
-------------------------------
Anything with no stub is answered 200 {} and recorded in logs/unmatched.log,
which prints the exact filename to create, plus the request body that came with
it. The loop is:

  1. run.bat, launch the game, let it fail
  2. open logs/unmatched.log
  3. create the files it names, fill in plausible JSON
  4. relaunch

_default.json
-------------
If present, it is the catch-all body for anything with no specific stub. The
unmatched log is still written first, so discovery keeps working. Useful once
you know the general response envelope the game expects.

_templates/
-----------
Starting points. Nothing in here is ever served; copy a file out to a real
name once the log tells you what that name is.

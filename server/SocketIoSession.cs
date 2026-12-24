using System.Net.WebSockets;
using System.Text;

namespace RNRServer;

/// <summary>
/// socket.io 0.9 protocol, which is what matchmaking speaks.
///
/// The handshake is NOT JSON. GET /socket.io/1/ must answer with plain text:
///
///     &lt;sid&gt;:&lt;heartbeat timeout&gt;:&lt;close timeout&gt;:&lt;transports&gt;
///
/// Answering it with {} is why the client then asked for
/// /socket.io/1/websocket/{} - it parsed our JSON body as the session id.
///
/// Frame format is &lt;type&gt;:&lt;id&gt;:&lt;endpoint&gt;:&lt;data&gt; with types:
///   0 disconnect  1 connect  2 heartbeat  3 message
///   4 JSON        5 event    6 ack        7 error      8 noop
/// </summary>
public static class SocketIoSession
{
    private const int HeartbeatTimeoutSeconds = 60;
    private const int CloseTimeoutSeconds = 60;
    private const int HeartbeatIntervalSeconds = 15;
    private const int HeartbeatReplyFloorSeconds = 5;

    /// <summary>Per-connection state. BuildReplies is shared, so this is threaded through.</summary>
    private sealed class ConnState
    {
        public DateTime LastHeartbeatReply = DateTime.MinValue;
    }

    /// <summary>True for the handshake URL, false for the websocket upgrade URL.</summary>
    public static bool IsHandshake(string path)
    {
        if (string.IsNullOrEmpty(path))
            return false;

        if (path.Contains("/websocket", StringComparison.OrdinalIgnoreCase))
            return false;

        string trimmed = path.TrimEnd('/');
        return trimmed.EndsWith("/socket.io/1", StringComparison.OrdinalIgnoreCase) ||
               trimmed.EndsWith("/socket.io", StringComparison.OrdinalIgnoreCase);
    }

    public static bool IsWebSocketPath(string path)
    {
        return !string.IsNullOrEmpty(path) &&
               path.Contains("/socket.io/", StringComparison.OrdinalIgnoreCase);
    }

    public static string BuildHandshake()
    {
        string sid = Guid.NewGuid().ToString("N").Substring(0, 16);
        return sid + ":" + HeartbeatTimeoutSeconds + ":" + CloseTimeoutSeconds + ":websocket,xhr-polling";
    }

    public static async Task HandleAsync(HttpContext ctx)
    {
        using WebSocket ws = await ctx.WebSockets.AcceptWebSocketAsync();

        string label = ctx.Request.Host.Host + ctx.Request.Path;
        Log.Line("SIO  open  " + label);

        using var cts = CancellationTokenSource.CreateLinkedTokenSource(ctx.RequestAborted);
        CancellationToken token = cts.Token;

        Task heartbeat = Task.CompletedTask;

        try
        {
            // socket.io expects the connect packet immediately on upgrade.
            await SendAsync(ws, "1::", token);

            heartbeat = HeartbeatLoopAsync(ws, token);
            await ReceiveLoopAsync(ws, new ConnState(), token);
        }
        catch (OperationCanceledException)
        {
        }
        catch (WebSocketException ex)
        {
            Log.Line("SIO  error " + ex.Message);
        }
        finally
        {
            cts.Cancel();
            try
            {
                await heartbeat;
            }
            catch
            {
            }
        }

        Log.Line("SIO  close " + label);
    }

    private static async Task HeartbeatLoopAsync(WebSocket ws, CancellationToken token)
    {
        while (!token.IsCancellationRequested && ws.State == WebSocketState.Open)
        {
            await Task.Delay(TimeSpan.FromSeconds(HeartbeatIntervalSeconds), token);

            if (ws.State != WebSocketState.Open)
                return;

            await SendAsync(ws, "2::", token);
        }
    }

    private static async Task ReceiveLoopAsync(WebSocket ws, ConnState state, CancellationToken token)
    {
        var buffer = new byte[32 * 1024];

        while (ws.State == WebSocketState.Open && !token.IsCancellationRequested)
        {
            var sb = new StringBuilder();
            WebSocketReceiveResult result;

            do
            {
                result = await ws.ReceiveAsync(new ArraySegment<byte>(buffer), token);

                if (result.MessageType == WebSocketMessageType.Close)
                {
                    await ws.CloseAsync(WebSocketCloseStatus.NormalClosure, "bye", CancellationToken.None);
                    return;
                }

                sb.Append(Encoding.UTF8.GetString(buffer, 0, result.Count));
            }
            while (!result.EndOfMessage);

            string frame = sb.ToString();
            if (frame.Length == 0)
                continue;

            Log.Line("SIO <-- " + Log.Clip(frame, 4000));

            foreach (string reply in BuildReplies(frame, state))
            {
                Log.Line("SIO --> " + Log.Clip(reply, 4000));
                await SendAsync(ws, reply, token);
            }
        }
    }

    private static IEnumerable<string> BuildReplies(string frame, ConnState state)
    {
        string[] parts = frame.Split(':', 4);
        string type = parts.Length > 0 ? parts[0] : string.Empty;
        string id   = parts.Length > 1 ? parts[1] : string.Empty;
        string data = parts.Length > 3 ? parts[3] : string.Empty;

        switch (type)
        {
            case "0":
                // client disconnect
                yield break;

            case "1":
            {
                // Namespace connect. The client sends 1::/socket.io/lobby and
                // waits for the same frame back; without the ack it gives up
                // after 10s, sends 0::/socket.io/lobby and reconnects forever.
                string ns = parts.Length > 2 ? parts[2] : string.Empty;
                Log.Line("SIO  note  namespace connect '" + (ns.Length > 0 ? ns : "(default)") + "' - acking");
                yield return "1::" + ns;
                yield break;
            }

            case "2":
            {
                // Answer the client's heartbeat, but never more than once every
                // few seconds. A straight echo makes both sides ping-pong at
                // network speed - that produced ~4500 heartbeats in two seconds.
                DateTime now = DateTime.UtcNow;
                if ((now - state.LastHeartbeatReply).TotalSeconds >= HeartbeatReplyFloorSeconds)
                {
                    state.LastHeartbeatReply = now;
                    yield return "2::";
                }
                yield break;
            }

            case "5":
            {
                string name = EventName(data);
                Log.Line("SIO  note  event '" + name + "'");

                // A trailing '+' on the id means the client wants an ack.
                if (id.Length > 0)
                {
                    string ackId = id.TrimEnd('+');
                    if (ackId.Length > 0)
                        yield return "6:::" + ackId;
                }

                string endpoint = parts.Length > 2 ? parts[2] : string.Empty;
                foreach (string scripted in Matchmaking.Reply(name, data, endpoint))
                    yield return scripted;

                yield break;
            }

            case "3":
            case "4":
                if (id.Length > 0)
                {
                    string ackId = id.TrimEnd('+');
                    if (ackId.Length > 0)
                        yield return "6:::" + ackId;
                }
                yield break;

            default:
                Log.Line("SIO  note  unhandled frame type '" + type + "'");
                yield break;
        }
    }

    private static string EventName(string json)
    {
        if (string.IsNullOrEmpty(json))
            return "(none)";

        var m = System.Text.RegularExpressions.Regex.Match(
            json, @"""name""\s*:\s*""(.*?)""");

        return m.Success ? m.Groups[1].Value : "(unparsed)";
    }

    private static async Task SendAsync(WebSocket ws, string text, CancellationToken token)
    {
        byte[] bytes = Encoding.UTF8.GetBytes(text);
        await ws.SendAsync(new ArraySegment<byte>(bytes), WebSocketMessageType.Text, true, token);
    }
}

/// <summary>
/// Scripted matchmaking. The client only ever emits two events, "authenticate"
/// and "find"; everything else in the protocol is driven by the server.
///
/// The payload wording below is inferred, but the sequence is not: the frontend
/// registers a handler for every name used here, and its "start_match" handler
/// is what calls
///
///   engine.call("ServerTravel",
///     "/Game/Maps/WorldMap/worldmap?game=/Game/Blueprints/GameModes/GameMode_LMS.GameMode_LMS_C")
///
/// one second later. So emitting start_match is what actually moves the game
/// out of the menu world and into the map.
/// </summary>
public static class Matchmaking
{
    private const string PlayerId = "76561198000000000";
    private const string PlayerName = "RaccoonFacts";

    public static IEnumerable<string> Reply(string eventName, string data, string endpoint)
    {
        switch (eventName)
        {
            case "authenticate":
                yield return Emit(endpoint, "user_authenticated",
                    "{\"success\":true" +
                    ",\"player_id\":\"" + PlayerId + "\"" +
                    ",\"player_name\":\"" + PlayerName + "\"" +
                    ",\"account_id\":\"" + PlayerId + "\"" +
                    ",\"is_deserter\":false" +
                    ",\"banned\":false" +
                    ",\"daily_playlist\":[]}");
                yield break;

            case "find":
                // Queue, match, then travel, in order on the same namespace.
                //
                // lobby_found is the fussy one. Its handler reads
                // e.lobby.is_custom_game directly, so a payload without a lobby
                // object throws inside the handler and the queue just sits there:
                //
                //   e.success && (... || e.lobby_found_for_user) &&
                //     t({... isCustomGame: e.lobby.is_custom_game})
                //
                // lobby_found_for_user:true also satisfies that guard without
                // depending on whether the lobby-flow state has settled yet.
                yield return Emit(endpoint, "queued_player",
                    "{\"success\":true,\"queued\":true,\"queue_size\":1" +
                    ",\"players_in_queue\":1,\"estimated_wait\":0}");

                yield return Emit(endpoint, "lobby_found", LobbyUpdateJson());

                yield return Emit(endpoint, "lobby_ready_for_game", LobbyUpdateJson());

                yield return Emit(endpoint, "start_match",
                    "{\"success\":true,\"match_id\":\"offline-match\"" +
                    ",\"lobby\":" + LobbyJson() +
                    ",\"server_ip\":\"127.0.0.1\",\"server_port\":7777" +
                    ",\"ip\":\"127.0.0.1\",\"port\":7777" +
                    ",\"server\":\"127.0.0.1:7777\"}");
                yield break;

            default:
                Log.Line("SIO  note  no scripted reply for event '" + eventName + "'");
                yield break;
        }
    }

    /// <summary>
    /// The full lobbyDataUpdate payload. The reducer destructures it like this:
    ///
    ///   var r = t.parties, o = t.server, i = t.spectators, a = t.lobby,
    ///       s = t.map_votes || {}, c = t.match_setup_state,
    ///       l = a.match_settings || {};
    ///   ... .set("server", o || e.lobby.server)
    ///
    /// so server, spectators, parties, map_votes and match_setup_state are all
    /// TOP LEVEL, not inside lobby. That matters because lobby.server is the
    /// argument handed to ExecQuickMatch:
    ///
    ///   i.lobby.isSpectator ? execSpectate(i.lobby.server)
    ///                       : execQuickMatch(i.lobby.server)
    ///
    /// With server nested inside lobby it never reached the state, so the native
    /// call has been receiving undefined on every attempt so far.
    ///
    /// match_setup_state: 0 = waiting on map setup, 1 = waiting on map travel,
    /// 2 = match setup complete, 3 = host ending match.
    /// </summary>
    private static string LobbyUpdateJson()
    {
        return "{\"success\":true" +
               ",\"lobby_found_for_user\":true" +
               ",\"isNewLobby\":true" +
               ",\"server\":\"127.0.0.1:7777\"" +
               ",\"spectators\":[]" +
               ",\"parties\":{}" +
               ",\"map_votes\":{}" +
               ",\"match_setup_state\":2" +
               ",\"lobby\":" + LobbyJson() +
               "}";
    }

    /// <summary>
    /// The inner lobby object. Field names taken from the reducer's own reads:
    /// a.id, a.chat_room_name, a.team_voice_room_id, a.game_mode, a.match_type,
    /// a.is_custom_game, a.game_host, a.is_match_in_play, a.playlist_type,
    /// a.match_settings, a.match_state, a.join_match_code.
    /// </summary>
    private static string LobbyJson()
    {
        // lobby.server is the argument the frontend hands to ExecQuickMatch:
        //
        //   i.lobby.isSpectator ? execSpectate(i.lobby.server)
        //                       : execQuickMatch(i.lobby.server)
        //
        // and C++ then builds
        //   {host}/matchmaking/dedicatedserver/get?region={that}&client_type=steam&version=...
        // so it is a region string, not an address. Without it the call went out
        // as "ExecQuickMatch undefined" and matchmaking failed before any HTTP.
        return "{\"id\":\"offline-lobby\"" +
               ",\"chat_room_name\":\"offline-lobby\"" +
               ",\"team_voice_room_id\":null" +
               ",\"game_mode\":\"LMS\"" +
               ",\"game_mode_options\":{}" +
               ",\"match_type\":1" +
               ",\"match_state\":\"2\"" +
               ",\"is_custom_game\":false" +
               ",\"game_host\":null" +
               ",\"is_match_in_play\":true" +
               ",\"playlist_type\":0" +
               ",\"join_match_code\":null" +
               ",\"waiting_on_autobalance\":false" +
               ",\"is_searching_for_server\":false" +
               ",\"match_settings\":{\"is_beta_voice_enabled\":false" +
               ",\"game_mode_options\":{}}" +
               ",\"players\":[{\"player_id\":\"" + PlayerId + "\"" +
               ",\"id\":\"" + PlayerId + "\"" +
               ",\"player_name\":\"" + PlayerName + "\"" +
               ",\"is_leader\":true,\"is_ready\":true}]" +
               ",\"server_ip\":\"127.0.0.1\",\"server_port\":7777}";
    }

    /// <summary>Builds a socket.io 0.9 event frame on the client's namespace.</summary>
    private static string Emit(string endpoint, string name, string argsJson)
    {
        return "5::" + (endpoint ?? string.Empty) + ":{\"name\":\"" + name + "\",\"args\":[" + argsJson + "]}";
    }
}

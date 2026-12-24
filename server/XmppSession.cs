using System.Net.WebSockets;
using System.Text;
using System.Text.RegularExpressions;

namespace RNRServer;

/// <summary>
/// Minimal XMPP-over-WebSocket responder, just enough for the game's bundled
/// Strophe.js to reach CONNECTED instead of blocking the frontend.
///
/// Handles both framings, chosen from whatever the client sends first:
///   - RFC 7395  : client sends &lt;open/&gt;, expects &lt;open/&gt; back
///   - legacy    : client sends &lt;stream:stream&gt;, expects &lt;stream:stream&gt; back
///
/// Every frame in and out is logged, so the real handshake can be read off the
/// transcript and this can be tightened up as needed.
/// </summary>
public sealed class XmppSession
{
    private enum Framing { Unknown, Rfc7395, Legacy }

    private const string NsFraming = "urn:ietf:params:xml:ns:xmpp-framing";
    private const string NsStream  = "http://etherx.jabber.org/streams";
    private const string NsSasl    = "urn:ietf:params:xml:ns:xmpp-sasl";
    private const string NsBind    = "urn:ietf:params:xml:ns:xmpp-bind";
    private const string NsSession = "urn:ietf:params:xml:ns:xmpp-session";

    private readonly WebSocket _ws;
    private readonly string _domain;
    private readonly string _peer;

    private Framing _framing = Framing.Unknown;
    private bool _authenticated;
    private string _user = "RaccoonFacts";
    private string _resource = "rnr";

    public XmppSession(WebSocket ws, string domain, string peer)
    {
        _ws = ws;
        _domain = string.IsNullOrWhiteSpace(domain) ? "prod.radicalheights.com" : domain;
        _peer = peer;
    }

    private string FullJid => _user + "@" + _domain + "/" + _resource;
    private string BareJid => _user + "@" + _domain;

    public static async Task HandleAsync(HttpContext ctx)
    {
        string requested = null;
        foreach (var proto in ctx.WebSockets.WebSocketRequestedProtocols)
        {
            if (string.Equals(proto, "xmpp", StringComparison.OrdinalIgnoreCase))
            {
                requested = proto;
                break;
            }
        }

        using WebSocket ws = requested != null
            ? await ctx.WebSockets.AcceptWebSocketAsync(requested)
            : await ctx.WebSockets.AcceptWebSocketAsync();

        string peer = ctx.Connection.RemoteIpAddress != null
            ? ctx.Connection.RemoteIpAddress.ToString()
            : "?";

        Log.Line("WS   open  " + ctx.Request.Host.Host + ctx.Request.Path +
                 "   subprotocol=" + (requested ?? "(none)"));

        var session = new XmppSession(ws, ctx.Request.Host.Host, peer);
        try
        {
            await session.PumpAsync(ctx.RequestAborted);
        }
        catch (OperationCanceledException)
        {
            // client went away
        }
        catch (WebSocketException ex)
        {
            Log.Line("WS   error " + ex.Message);
        }

        Log.Line("WS   close " + ctx.Request.Host.Host + ctx.Request.Path);
    }

    private async Task PumpAsync(CancellationToken token)
    {
        var buffer = new byte[32 * 1024];

        while (_ws.State == WebSocketState.Open && !token.IsCancellationRequested)
        {
            var sb = new StringBuilder();
            WebSocketReceiveResult result;

            do
            {
                result = await _ws.ReceiveAsync(new ArraySegment<byte>(buffer), token);

                if (result.MessageType == WebSocketMessageType.Close)
                {
                    await _ws.CloseAsync(WebSocketCloseStatus.NormalClosure, "bye", CancellationToken.None);
                    return;
                }

                sb.Append(Encoding.UTF8.GetString(buffer, 0, result.Count));
            }
            while (!result.EndOfMessage);

            string frame = sb.ToString().Trim();
            if (frame.Length == 0)
                continue;

            Log.Line("WS  <-- [" + _framing + "] " + Log.Clip(frame, 2000));

            foreach (string reply in BuildReplies(frame))
            {
                Log.Line("WS  --> " + Log.Clip(reply, 2000));
                await SendAsync(reply, token);
            }
        }
    }

    private async Task SendAsync(string xml, CancellationToken token)
    {
        byte[] bytes = Encoding.UTF8.GetBytes(xml);
        await _ws.SendAsync(new ArraySegment<byte>(bytes), WebSocketMessageType.Text, true, token);
    }

    private IEnumerable<string> BuildReplies(string frame)
    {
        // Order matters: the more specific elements are nested inside <iq>.

        if (Has(frame, "close"))
        {
            yield return "<close xmlns='" + NsFraming + "'/>";
            yield break;
        }

        if (Has(frame, "open"))
        {
            _framing = Framing.Rfc7395;
            yield return "<open xmlns='" + NsFraming + "' from='" + _domain +
                         "' id='" + NewId() + "' version='1.0' xml:lang='en'/>";
            yield return Features();
            yield break;
        }

        if (Has(frame, "stream:stream") || Has(frame, "stream"))
        {
            _framing = Framing.Legacy;
            yield return "<stream:stream xmlns='jabber:client' xmlns:stream='" + NsStream +
                         "' from='" + _domain + "' id='" + NewId() + "' version='1.0' xml:lang='en'>";
            yield return Features();
            yield break;
        }

        if (Has(frame, "auth"))
        {
            ReadPlainCredentials(frame);
            _authenticated = true;
            yield return "<success xmlns='" + NsSasl + "'/>";
            yield break;
        }

        if (frame.Contains("<bind", StringComparison.OrdinalIgnoreCase))
        {
            string requested = InnerText(frame, "resource");
            if (!string.IsNullOrWhiteSpace(requested))
                _resource = requested.Trim();

            yield return "<iq type='result' id='" + IqId(frame) + "'>" +
                         "<bind xmlns='" + NsBind + "'><jid>" + Esc(FullJid) + "</jid></bind></iq>";
            yield break;
        }

        if (frame.Contains("<session", StringComparison.OrdinalIgnoreCase))
        {
            yield return "<iq type='result' id='" + IqId(frame) + "' from='" + _domain + "'/>";
            yield break;
        }

        if (Has(frame, "presence"))
        {
            yield return "<presence from='" + Esc(FullJid) + "' to='" + Esc(FullJid) + "'/>";
            yield break;
        }

        if (Has(frame, "iq"))
        {
            string id = IqId(frame);

            if (frame.Contains("jabber:iq:roster", StringComparison.OrdinalIgnoreCase))
            {
                yield return "<iq type='result' id='" + id + "' to='" + Esc(FullJid) + "'>" +
                             "<query xmlns='jabber:iq:roster'/></iq>";
                yield break;
            }

            if (frame.Contains("http://jabber.org/protocol/disco#items", StringComparison.OrdinalIgnoreCase))
            {
                yield return "<iq type='result' id='" + id + "' from='" + _domain + "' to='" + Esc(FullJid) + "'>" +
                             "<query xmlns='http://jabber.org/protocol/disco#items'/></iq>";
                yield break;
            }

            if (frame.Contains("http://jabber.org/protocol/disco#info", StringComparison.OrdinalIgnoreCase))
            {
                yield return "<iq type='result' id='" + id + "' from='" + _domain + "' to='" + Esc(FullJid) + "'>" +
                             "<query xmlns='http://jabber.org/protocol/disco#info'>" +
                             "<identity category='server' type='im' name='RNR Offline'/>" +
                             "<feature var='http://jabber.org/protocol/disco#info'/>" +
                             "</query></iq>";
                yield break;
            }

            // Generic ack. Keeps Strophe's request queue draining.
            yield return "<iq type='result' id='" + id + "' from='" + _domain + "' to='" + Esc(FullJid) + "'/>";
            yield break;
        }

        if (Has(frame, "message"))
        {
            // Echo nothing; the client does not wait on it.
            yield break;
        }

        Log.Line("WS   note  unhandled frame, no reply sent");
    }

    private string Features()
    {
        if (!_authenticated)
        {
            return "<stream:features xmlns:stream='" + NsStream + "'>" +
                   "<mechanisms xmlns='" + NsSasl + "'>" +
                   "<mechanism>PLAIN</mechanism>" +
                   "<mechanism>ANONYMOUS</mechanism>" +
                   "</mechanisms></stream:features>";
        }

        return "<stream:features xmlns:stream='" + NsStream + "'>" +
               "<bind xmlns='" + NsBind + "'/>" +
               "<session xmlns='" + NsSession + "'/>" +
               "</stream:features>";
    }

    /// <summary>Pulls the username out of a SASL PLAIN payload if present.</summary>
    private void ReadPlainCredentials(string frame)
    {
        try
        {
            var m = Regex.Match(frame, @"<auth[^>]*>([^<]*)</auth>", RegexOptions.IgnoreCase);
            if (!m.Success)
                return;

            string b64 = m.Groups[1].Value.Trim();
            if (b64.Length == 0)
                return;

            string decoded = Encoding.UTF8.GetString(Convert.FromBase64String(b64));
            string[] parts = decoded.Split('\0');

            // PLAIN is authzid \0 authcid \0 password
            string authcid = parts.Length >= 2 ? parts[1] : parts[0];
            if (!string.IsNullOrWhiteSpace(authcid))
            {
                int at = authcid.IndexOf('@');
                _user = at > 0 ? authcid.Substring(0, at) : authcid;
                Log.Line("WS   note  SASL PLAIN user='" + _user + "'");
            }
        }
        catch (Exception ex)
        {
            Log.Line("WS   note  could not decode SASL payload: " + ex.Message);
        }
    }

    private static bool Has(string frame, string element)
    {
        return Regex.IsMatch(frame, @"<\s*(?:\w+:)?" + Regex.Escape(element) + @"(\s|>|/>)", RegexOptions.IgnoreCase);
    }

    private static string IqId(string frame)
    {
        var m = Regex.Match(frame, @"\bid\s*=\s*(['""])(.*?)\1", RegexOptions.IgnoreCase);
        return m.Success ? Esc(m.Groups[2].Value) : NewId();
    }

    private static string InnerText(string frame, string element)
    {
        var m = Regex.Match(frame,
            @"<\s*(?:\w+:)?" + Regex.Escape(element) + @"[^>]*>(.*?)<\s*/\s*(?:\w+:)?" + Regex.Escape(element) + @"\s*>",
            RegexOptions.IgnoreCase | RegexOptions.Singleline);
        return m.Success ? m.Groups[1].Value : null;
    }

    private static string NewId()
    {
        return Guid.NewGuid().ToString("N").Substring(0, 12);
    }

    private static string Esc(string s)
    {
        if (string.IsNullOrEmpty(s))
            return string.Empty;

        return s.Replace("&", "&amp;")
                .Replace("<", "&lt;")
                .Replace(">", "&gt;")
                .Replace("\"", "&quot;")
                .Replace("'", "&apos;");
    }
}

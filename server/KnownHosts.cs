namespace RNRServer;

/// <summary>
/// Every backend hostname referenced by ShooterGame/Config/DefaultEngine.ini.
/// Used for certificate SANs and for the hosts-file block in setup.ps1.
/// </summary>
public static class KnownHosts
{
    public static readonly string[] Services =
    {
        "login", "matchmaking", "commerce", "relationship",
        "news", "stats", "chat", "telemetry"
    };

    /// <summary>Public environments (radicalheights.com).</summary>
    public static readonly string[] PublicEnvs = { "prod", "staging" };

    /// <summary>Internal BossKey dev environments (rnr.corp.bosskey.com).</summary>
    public static readonly string[] CorpEnvs = { "dev", "romain", "billy", "kyle", "fidelity" };

    /// <summary>Flat list of every service hostname across every environment.</summary>
    public static string[] All()
    {
        var list = new List<string>();

        foreach (var env in PublicEnvs)
        {
            list.Add(env + ".radicalheights.com");
            foreach (var svc in Services)
                list.Add(svc + "." + env + ".radicalheights.com");
        }

        foreach (var env in CorpEnvs)
        {
            list.Add(env + ".rnr.corp.bosskey.com");
            foreach (var svc in Services)
                list.Add(svc + "." + env + ".rnr.corp.bosskey.com");
        }

        list.Add("radicalheights.com");
        list.Add("www.radicalheights.com");
        list.Add("hair1.corp.bosskey.com");
        list.Add("localhost");

        return list.Distinct(StringComparer.OrdinalIgnoreCase).ToArray();
    }

    /// <summary>
    /// SAN entries for the leaf certificate: every explicit hostname plus the
    /// wildcards, so an endpoint we have not catalogued still validates.
    /// </summary>
    public static string[] CertNames()
    {
        var list = new List<string>(All());

        list.Add("*.radicalheights.com");
        foreach (var env in PublicEnvs)
            list.Add("*." + env + ".radicalheights.com");

        list.Add("*.corp.bosskey.com");
        list.Add("*.rnr.corp.bosskey.com");
        foreach (var env in CorpEnvs)
            list.Add("*." + env + ".rnr.corp.bosskey.com");

        return list.Distinct(StringComparer.OrdinalIgnoreCase).ToArray();
    }
}

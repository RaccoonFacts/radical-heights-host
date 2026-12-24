using System.Net;
using System.Security.Cryptography;
using System.Security.Cryptography.X509Certificates;
using System.Text;

namespace RNRServer;

/// <summary>
/// Generates a local root CA and a leaf certificate covering every RNR backend
/// hostname. RSA-2048 / SHA-256 on purpose: the game links OpenSSL 1.0.2
/// (libeay32.dll / ssleay32.dll), which will not negotiate ECDSA reliably.
/// </summary>
public static class CertAuthority
{
    private const string Password = "rnr";

    /// <summary>
    /// Creates (or loads) certs/rnr-ca.pfx, certs/rnr-ca.pem and certs/rnr-leaf.pfx.
    /// Returns the leaf certificate, with private key, ready for Kestrel.
    /// </summary>
    public static X509Certificate2 EnsureCertificates(string dir, string[] dnsNames, out string caPemPath)
    {
        Directory.CreateDirectory(dir);

        string caPfxPath   = Path.Combine(dir, "rnr-ca.pfx");
        string leafPfxPath = Path.Combine(dir, "rnr-leaf.pfx");
        caPemPath          = Path.Combine(dir, "rnr-ca.pem");

        X509Certificate2 ca;
        if (File.Exists(caPfxPath))
        {
            ca = new X509Certificate2(File.ReadAllBytes(caPfxPath), Password, X509KeyStorageFlags.Exportable);
        }
        else
        {
            ca = CreateCa();
            File.WriteAllBytes(caPfxPath, ca.Export(X509ContentType.Pfx, Password));
            Console.WriteLine("  created   : " + caPfxPath);
        }

        if (!File.Exists(caPemPath))
        {
            File.WriteAllText(caPemPath, ToPem(ca), new UTF8Encoding(false));
            Console.WriteLine("  created   : " + caPemPath);
        }

        if (File.Exists(leafPfxPath))
        {
            var existing = new X509Certificate2(File.ReadAllBytes(leafPfxPath), Password, X509KeyStorageFlags.Exportable);
            if (existing.NotAfter > DateTime.Now.AddDays(30))
                return existing;
            Console.WriteLine("  leaf expiring, regenerating");
        }

        var leaf = CreateLeaf(ca, dnsNames);
        File.WriteAllBytes(leafPfxPath, leaf.Export(X509ContentType.Pfx, Password));
        Console.WriteLine("  created   : " + leafPfxPath + "  (" + dnsNames.Length + " SAN entries)");
        return leaf;
    }

    private static X509Certificate2 CreateCa()
    {
        using var rsa = RSA.Create(2048);

        var request = new CertificateRequest(
            new X500DistinguishedName("CN=RNR Local Root CA, O=RNR Offline"),
            rsa,
            HashAlgorithmName.SHA256,
            RSASignaturePadding.Pkcs1);

        request.CertificateExtensions.Add(
            new X509BasicConstraintsExtension(true, false, 0, true));
        request.CertificateExtensions.Add(
            new X509KeyUsageExtension(
                X509KeyUsageFlags.KeyCertSign | X509KeyUsageFlags.CrlSign | X509KeyUsageFlags.DigitalSignature,
                true));
        request.CertificateExtensions.Add(
            new X509SubjectKeyIdentifierExtension(request.PublicKey, false));

        using var selfSigned = request.CreateSelfSigned(
            DateTimeOffset.UtcNow.AddDays(-1),
            DateTimeOffset.UtcNow.AddYears(10));

        // Round-trip through PFX so the private key is exportable and persisted.
        return new X509Certificate2(
            selfSigned.Export(X509ContentType.Pfx, Password),
            Password,
            X509KeyStorageFlags.Exportable);
    }

    private static X509Certificate2 CreateLeaf(X509Certificate2 ca, string[] dnsNames)
    {
        using var rsa = RSA.Create(2048);

        var request = new CertificateRequest(
            new X500DistinguishedName("CN=*.prod.radicalheights.com, O=RNR Offline"),
            rsa,
            HashAlgorithmName.SHA256,
            RSASignaturePadding.Pkcs1);

        request.CertificateExtensions.Add(
            new X509BasicConstraintsExtension(false, false, 0, false));
        request.CertificateExtensions.Add(
            new X509KeyUsageExtension(
                X509KeyUsageFlags.DigitalSignature | X509KeyUsageFlags.KeyEncipherment,
                false));
        request.CertificateExtensions.Add(
            new X509EnhancedKeyUsageExtension(
                new OidCollection { new Oid("1.3.6.1.5.5.7.3.1") }, // serverAuth
                false));

        var san = new SubjectAlternativeNameBuilder();
        foreach (var name in dnsNames)
            san.AddDnsName(name);
        san.AddIpAddress(IPAddress.Loopback);
        san.AddIpAddress(IPAddress.IPv6Loopback);
        request.CertificateExtensions.Add(san.Build());

        request.CertificateExtensions.Add(
            new X509SubjectKeyIdentifierExtension(request.PublicKey, false));

        var serial = new byte[16];
        RandomNumberGenerator.Fill(serial);
        serial[0] &= 0x7F; // keep it positive

        using var signed = request.Create(
            ca,
            DateTimeOffset.UtcNow.AddDays(-1),
            DateTimeOffset.UtcNow.AddYears(5),
            serial);

        using var withKey = signed.CopyWithPrivateKey(rsa);

        return new X509Certificate2(
            withKey.Export(X509ContentType.Pfx, Password),
            Password,
            X509KeyStorageFlags.Exportable);
    }

    private static string ToPem(X509Certificate2 cert)
    {
        string b64 = Convert.ToBase64String(cert.RawData);
        var sb = new StringBuilder();
        sb.Append("-----BEGIN CERTIFICATE-----\n");
        for (int i = 0; i < b64.Length; i += 64)
            sb.Append(b64, i, Math.Min(64, b64.Length - i)).Append('\n');
        sb.Append("-----END CERTIFICATE-----\n");
        return sb.ToString();
    }
}

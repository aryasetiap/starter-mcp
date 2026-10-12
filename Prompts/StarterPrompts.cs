using System.ComponentModel;
using ModelContextProtocol.Server;

namespace starter_mcp.Prompts;

/// <summary>
/// Menyediakan prompt instruksi, domain rules, dan contoh kueri untuk MCP Server ini.
/// Diekspos secara dinamis ke Assistant API via protokol MCP (prompts/get).
/// </summary>
[McpServerPromptType]
public class StarterPrompts
{
    [McpServerPrompt(Name = "classifier_prompt")]
    [Description("Prompt instruksi untuk intent classification, pemetaan tool, dan aturan domain")]
    public string GetClassifierPrompt()
    {
        return "Anda adalah sistem klasifikasi intent dan ekstraksi argumen untuk Satu APBN - Domain Starter.\n" +
               "Tugas Anda adalah memetakan pertanyaan pengguna ke tool MCP yang tersedia.\n\n" +
               "Daftar Tool:\n" +
               "1. sample_tool (argumen: query [string], format [string?]) - contoh tool pemrosesan input.\n\n" +
               "ATURAN KLASIFIKASI:\n" +
               "- Ekstraksi entitas kunci dari pertanyaan pengguna.\n" +
               "- Gunakan format output JSON yang valid.\n\n" +
               "Contoh Output:\n" +
               "{\n" +
               "  \"tool\": \"sample_tool\",\n" +
               "  \"arguments\": { \"query\": \"contoh query input\", \"format\": \"markdown\" }\n" +
               "}";
    }

    [McpServerPrompt(Name = "domain_rules")]
    [Description("Aturan spesifik domain bisnis untuk format jawaban, visualisasi, dan batasan penyajian data")]
    public string GetDomainRules()
    {
        return "ATURAN DOMAIN STARTER:\n" +
               "1. Sajikan data dalam format yang jelas dan terstruktur (tabel markdown untuk data tabular).\n" +
               "2. Zero Dummy Data: Jika data tidak ditemukan, informasikan secara transparan tanpa mengarang nilai tiruan.";
    }
}

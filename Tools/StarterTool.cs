using System.ComponentModel;
using ModelContextProtocol.Server;

namespace starter_mcp.Tools;

/// <summary>
/// Contoh MCP Tool minimal.
/// Tambahkan tool lain dengan menambahkan method beratribut [McpServerTool] di class ini
/// atau membuat class tool baru dengan atribut [McpServerToolType].
/// </summary>
[McpServerToolType]
public class StarterTool
{
    [McpServerTool(Name = "sample_tool")]
    [Description("Contoh tool yang mendemonstrasikan penerimaan parameter dan pengembalian respons dari MCP server.")]
    public async Task<string> ExecuteSample(
        [Description("Pesan atau query input yang ingin diproses")] string query,
        [Description("Format output: 'markdown' atau 'json' (default: markdown)")] string? format = "markdown")
    {
        // Simulasi proses
        await Task.Yield();

        if (string.IsNullOrWhiteSpace(query))
        {
            return "Query tidak boleh kosong.";
        }

        if (format?.ToLowerInvariant() == "json")
        {
            return $"{{\"status\":\"success\",\"echo\":\"{query}\",\"timestamp\":\"{DateTime.UtcNow:O}\"}}";
        }

        return $"### Hasil Pemrosesan MCP\n- **Input**: {query}\n- **Waktu**: {DateTime.Now:yyyy-MM-dd HH:mm:ss}\n- **Status**: Berhasil dieksekusi.";
    }
}

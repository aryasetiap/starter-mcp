# Starter MCP Server — Satu APBN

Template resmi MCP (Model Context Protocol) Server untuk ekosistem **Satu APBN**. Mendukung **dual transport** (stdio dan HTTP/SSE), modular, tanpa keterikatan database bawaan, dan dapat di-clone dalam 1 perintah.

---

## 🚀 Quick Clone (1 Perintah)

Gunakan `clone.js` untuk membuat MCP Server baru secara instan:

```bash
# Format: node clone.js <nama-mcp> [port]
node clone.js pr-budget         # Membuat ../pr-budget.mcp/ pada port 5160
node clone.js pr-tax 5170       # Membuat ../pr-tax.mcp/ pada port 5170
node clone.js kn-asset 5180     # Membuat ../kn-asset.mcp/ pada port 5180
```

Script akan otomatis:
1. Menyalin folder dan merename file project (`.csproj`, `Tool.cs`, `Prompts.cs`).
2. Menyesuaikan namespace C#, class names, server name, dan HTTP port.
3. Mengupdate file konfigurasi (`launchSettings.json`, `Dockerfile`, `run-mcp.sh`, `claude_desktop_config.json`).
4. Membersihkan sisa build artifacts (`bin/`, `obj/`, `.git/`, `clone.js`).

---

## 📁 Struktur Project

```
starter.mcp/
├── Program.cs                    # Entry point dual transport (stdio + HTTP/SSE)
├── starter.mcp.csproj            # .NET 10 project file (MCP SDK + Serilog)
├── Tools/
│   └── StarterTool.cs            # Definisi MCP Tools ([McpServerToolType])
├── Prompts/
│   └── StarterPrompts.cs         # Definisi MCP Prompts ([McpServerPromptType])
├── Properties/
│   └── launchSettings.json       # Profil stdio & http (default port 5160)
├── appsettings.json              # Konfigurasi Production (placeholder env var)
├── appsettings.Development.json  # Konfigurasi Development lokal
├── Dockerfile                    # Docker build multi-stage (mode HTTP)
├── run-mcp.sh                    # Wrapper script untuk Claude Desktop
├── claude_desktop_config.json    # Contoh config Claude Desktop
├── clone.js                      # Script automasi clone
└── README.md                     # Dokumentasi & panduan resep
```

---

## 🛠️ Cara Menjalankan

### 1. Mode HTTP/SSE (Rekomendasi untuk Satu APBN)
Digunakan oleh `assistant.api`, testing via browser, atau deployment container:
```bash
dotnet run --http
# Endpoint MCP: http://localhost:5160/mcp
```

### 2. Mode stdio
Digunakan oleh **Claude Desktop**, **VS Code**, atau **Cursor**:
```bash
dotnet run
```

---

## 🧩 Menambahkan Tools & Prompts

### Menambahkan Tool Baru
Cukup tambahkan method dengan atribut `[McpServerTool]` di dalam class yang memiliki atribut `[McpServerToolType]`:

```csharp
[McpServerToolType]
public class MyTool
{
    [McpServerTool(Name = "hitung_alokasi")]
    [Description("Menghitung alokasi anggaran berdasarkan persentase pagu.")]
    public async Task<string> HitungAlokasi(
        [Description("Nilai pagu total (dalam Rupiah)")] decimal pagu,
        [Description("Persentase alokasi (0 - 100)")] decimal persen)
    {
        var hasil = pagu * (persen / 100m);
        return $"Alokasi ({persen}%): Rp {hasil:N0}";
    }
}
```

### Menambahkan Prompt Baru
Tambahkan method dengan atribut `[McpServerPrompt]` di dalam class yang memiliki atribut `[McpServerPromptType]`:

```csharp
[McpServerPromptType]
public class MyPrompts
{
    // 1. Classifier Prompt (Wajib): Memetakan intent pertanyaan ke tool MCP
    [McpServerPrompt(Name = "classifier_prompt")]
    [Description("Prompt klasifikasi intent untuk domain ini")]
    public string GetClassifierPrompt()
    {
        return "Anda adalah classifier Satu APBN - Domain Anggaran...\n" +
               "Tool yang tersedia:\n" +
               "- hitung_alokasi(pagu, persen)\n\n" +
               "Contoh Output:\n" +
               "{\"tool\": \"hitung_alokasi\", \"arguments\": {\"pagu\": 1000000, \"persen\": 15}}";
    }

    // 2. Domain Rules (Direkomendasikan): Aturan format jawaban & skala nominal
    [McpServerPrompt(Name = "domain_rules")]
    [Description("Aturan domain dan panduan penyajian jawaban")]
    public string GetDomainRules()
    {
        return "ATURAN DOMAIN ANGGARAN:\n" +
               "1. Sajikan data menggunakan tabel markdown yang rapi.\n" +
               "2. Zero Dummy Data: Jika data kosong, tampilkan '-' dan jangan mengarang angka pengganti.";
    }
}
```

---

## 🍳 Resep Penambahan Sumber Data (Flavors)

### Flavor A: Database SQL Server / DWH (EF Core)
Cocok untuk MCP data warehouse seperti `pr-debt.mcp` dan `pr-eis.mcp`.

1. **Install Package**:
   ```bash
   dotnet add package Microsoft.EntityFrameworkCore.SqlServer --version 9.0.0
   ```

2. **Buat DbContext** di `Data/AppDbContext.cs`:
   ```csharp
   namespace starter_mcp.Data;
   public class AppDbContext(DbContextOptions<AppDbContext> options) : DbContext(options)
   {
       public DbSet<MyEntity> Entities { get; set; }
   }
   ```

3. **Daftarkan di `Program.cs` (`RegisterServices`)**:
   ```csharp
   services.AddDbContext<AppDbContext>(options =>
       options.UseSqlServer(ResolveEnvVars(configuration.GetConnectionString("DefaultConnection") ?? "")));
   ```

---

### Flavor B: Database PostgreSQL
1. **Install Package**:
   ```bash
   dotnet add package Npgsql.EntityFrameworkCore.PostgreSQL --version 9.0.0
   ```

2. **Daftarkan di `Program.cs` (`RegisterServices`)**:
   ```csharp
   services.AddDbContext<AppDbContext>(options =>
       options.UseNpgsql(ResolveEnvVars(configuration.GetConnectionString("DefaultConnection") ?? "")));
   ```

---

### Flavor C: Vector Database / pgvector (RAG Semantik)
Cocok untuk pencarian semantik dokumen kebijakan / peraturan APBN.

1. **Install Package**:
   ```bash
   dotnet add package Pgvector.EntityFrameworkCore --version 0.2.1
   dotnet add package Npgsql.EntityFrameworkCore.PostgreSQL --version 9.0.0
   ```

2. **Konfigurasi DbContext**:
   ```csharp
   public class VectorDbContext(DbContextOptions<VectorDbContext> options) : DbContext(options)
   {
       public DbSet<DocumentChunk> Chunks { get; set; }

       protected override void OnModelCreating(ModelBuilder modelBuilder)
       {
           modelBuilder.HasPostgresExtension("vector");
           modelBuilder.Entity<DocumentChunk>()
               .Property(e => e.Embedding)
               .HasColumnType("vector(1536)"); // Sesuaikan dimensi model embedding
       }
   }
   ```

3. **Query Semantik di Tool**:
   ```csharp
   var results = await db.Chunks
       .OrderBy(c => c.Embedding.CosineDistance(queryVector))
       .Take(5)
       .ToListAsync();
   ```

---

### Flavor D: External REST API / Microservice
Cocok untuk MCP yang berinteraksi dengan API lain (seperti `web-search.mcp`).

1. **Daftarkan `HttpClient` di `Program.cs` (`RegisterServices`)**:
   ```csharp
   services.AddHttpClient("ExternalApi", client =>
   {
       client.BaseAddress = new Uri("https://api.kemenkeu.go.id/");
       client.Timeout = TimeSpan.FromSeconds(30);
   });
   ```

2. **Inject `IHttpClientFactory` ke dalam Tool**:
   ```csharp
   [McpServerToolType]
   public class ApiTool(IHttpClientFactory httpClientFactory)
   {
       [McpServerTool(Name = "fetch_data")]
       public async Task<string> FetchData(string id)
       {
           var client = httpClientFactory.CreateClient("ExternalApi");
           return await client.GetStringAsync($"/items/{id}");
       }
   }
   ```

---

## 🔗 Integrasi ke Assistant API Satu APBN

Setelah membuat MCP Server baru (misal `pr-budget.mcp` di port `5170`), daftarkan ke `assistant.api`:

Buka `assistant.api/appsettings.Development.json` (atau `appsettings.json`):
```json
{
  "Mcp": {
    "Servers": {
      "budget": "http://localhost:5170/mcp"
    }
  }
}
```

Assistant API akan secara otomatis membaca Tool dan Prompts yang diekspos oleh MCP Server Anda saat startup!

---

## 🔒 Keamanan

1. **Header Auth `X-MCP-Key`**: Dalam mode HTTP, server memvalidasi header `X-MCP-Key` jika konfigurasi `Mcp:ApiKey` diisi.
2. **Standard Output Isolation**: Pada mode stdio, `Console.Out` dialihkan ke `Console.Error` sehingga hanya protokol JSON MCP yang keluar melalui stdout stream.
3. **Environment Placeholders**: Mendukung placeholder `${ENV_VAR:default_value}` pada `appsettings.json` agar credentials production tidak ter-commit ke git.

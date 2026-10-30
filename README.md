# Starter MCP Server — Satu APBN

Template resmi MCP (Model Context Protocol) Server untuk ekosistem **Satu APBN**. Mendukung mode HTTP/SSE untuk integrasi `assistant.api`, modular, tanpa keterikatan database bawaan, dan dapat di-clone dalam 1 perintah.

> 📖 **Panduan Lengkap untuk Programmer**: Lihat [PANDUAN_PEMBUATAN_MCP.md](PANDUAN_PEMBUATAN_MCP.md) untuk tutorial *step-by-step* pembuatan MCP dari awal hingga deployment.

---

## Skill untuk AI Coding Agent

Skill project [`mcp-developer`](.agents/skills/mcp-developer/SKILL.md) memandu scaffolding, tools/prompts, capability manifest, keamanan konfigurasi, pengujian, dan registrasi melalui IAM.

Contoh pemakaian pada coding agent yang mendukung skills:

```text
Gunakan $mcp-developer untuk membuat MCP domain anggaran dari starter.mcp.
```

Skill berada di `.agents/skills/mcp-developer/` di dalam repository ini dan otomatis disalin oleh `clone.js` ke project MCP baru, beserta panduan dan kebijakan data yang dirujuknya. Programmer cukup membuka repository template atau hasil clone, tanpa workspace Satu APBN. Ketersediaan otomatis mengikuti dukungan discovery skill pada agent; jika belum terdeteksi, minta agent membaca `.agents/skills/mcp-developer/SKILL.md` langsung.

---

## 🚀 Quick Clone (1 Perintah)

Gunakan `clone.js` untuk membuat MCP Server baru secara instan:

```bash
# Format: node clone.js <nama-mcp> [port]
node clone.js pr-budget         # Membuat ../pr-budget.mcp/ pada default port 5170
node clone.js pr-tax 5175       # Membuat ../pr-tax.mcp/ pada port 5175
node clone.js kn-asset 5180     # Membuat ../kn-asset.mcp/ pada port 5180
```

Script akan otomatis:
1. Menyalin folder dan merename file project (`.csproj`, `Tool.cs`, `Prompts.cs`).
2. Menyesuaikan namespace C#, class names, server name, dan HTTP port.
3. Mengupdate file konfigurasi (`launchSettings.json`, `Dockerfile`, `appsettings.json`).
4. Menyediakan template `appsettings.Development.json` lokal yang aman dari commit git.
5. Membersihkan sisa build artifacts (`bin/`, `obj/`, `.git/`, `clone.js`).

---

## 📁 Struktur Project

```
starter.mcp/
├── .agents/                       # Skill mcp-developer dan kebijakan data lokal
├── AGENTS.md                      # Instruksi agent untuk repository ini
├── Program.cs                     # Entry point HTTP/SSE & auth middleware
├── starter.mcp.csproj             # .NET 10 project file (MCP SDK + Serilog)
├── PANDUAN_PEMBUATAN_MCP.md       # Panduan step-by-step pembuatan MCP baru
├── Tools/
│   └── StarterTool.cs             # Definisi MCP Tools ([McpServerToolType])
├── Prompts/
│   └── StarterPrompts.cs          # Definisi MCP Prompts ([McpServerPromptType])
├── Properties/
│   └── launchSettings.json        # Profil http (default port 5170)
├── appsettings.json               # Konfigurasi Production (placeholder env var)
├── appsettings.Development.json   # Konfigurasi Development lokal (untracked oleh .gitignore)
├── appsettings.Development.json.example # Contoh template development yang aman di-commit
├── Dockerfile                     # Docker build multi-stage (mode HTTP)
├── clone.js                       # Script automasi clone
└── README.md                      # Dokumentasi & panduan resep
```

---

## 🛠️ Cara Menjalankan

### Mode HTTP/SSE (Standar Satu APBN)
Digunakan oleh `assistant.api`, testing via browser, atau deployment container:
```bash
# Menggunakan default port (5170)
dotnet run --http

# Atau dengan custom port via argument:
dotnet run --http --port 5175

# Atau via environment variable:
PORT=5175 dotnet run --http
```
- **Endpoint MCP**: `http://localhost:5170/mcp`
- **Health Check**: `http://localhost:5170/healthz`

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
Tambahkan method dengan atribut `[McpServerPrompt]` di dalam class yang memiliki atribut `[McpServerPromptType]` (`classifier_prompt`, `domain_rules`, dan `capability_manifest`):

```csharp
[McpServerPromptType]
public class MyPrompts
{
    // 1. Classifier Prompt (Wajib): Memetakan intent pertanyaan ke tool MCP
    [McpServerPrompt(Name = "classifier_prompt")]
    [Description("Prompt klasifikasi intent untuk domain ini")]
    public string GetClassifierPrompt()
    {
        return "Anda adalah sistem klasifikasi intent dan ekstraksi argumen untuk Satu APBN - Domain Anggaran...\n" +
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

    // 3. Capability Manifest (Wajib untuk Dynamic Routing): Profil routing otonom
    [McpServerPrompt(Name = "capability_manifest")]
    [Description("Manifest profil kapabilitas routing dinamis untuk domain ini")]
    public string GetCapabilityManifest()
    {
        return """
        {
          "ServerKey": "budget",
          "RouterDescription": "- \"budget\": Untuk pertanyaan dan operasi terkait domain anggaran.",
          "Aliases": ["Budget MCP", "budget", "pr-budget", "budget mcp"],
          "RoutingHints": [
            { "Phrase": "alokasi anggaran", "Weight": 10 }
          ],
          "PagePathRules": [
            { "Contains": "budget", "Priority": 80 }
          ],
          "IcaHints": ["anggaran", "alokasi"],
          "ClarificationGroup": null,
          "ClarificationLabel": null,
          "ClarificationOrder": 0,
          "SourceLabel": "Database Anggaran",
          "AgentDomainName": "Domain Anggaran",
          "ScopeGuard": "\n\nCRITICAL DIRECTIVE (STRICT BUDGET MODE):\n1. Anda sedang dikonfigurasi dalam mode sektor khusus: **Budget MCP**.\n2. Anda HANYA diizinkan menjawab pertanyaan yang berkaitan dengan domain ini.",
          "ToolNamePatterns": ["hitung_alokasi"]
        }
        """;
    }
}
```

---

## 🍳 Resep Penambahan Sumber Data (Flavors)

### Flavor A: Database SQL Server / DWH (EF Core)
Cocok untuk MCP data warehouse seperti `pr-debt.mcp`, `pr-eis.mcp`, dan `hr-analytics.mcp`.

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

4. **Konfigurasi Connection String**:
   Letakkan string koneksi di `appsettings.Development.json` (bukan di `appsettings.json`):
   ```json
   {
     "ConnectionStrings": {
       "DefaultConnection": "Server=10.x.x.x,1433;Database=DB_APP;User Id=user;Password=pass;TrustServerCertificate=True;"
     }
   }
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
Cocok untuk MCP yang berinteraksi dengan API eksternal (seperti `web-search.mcp` atau agregator microservice).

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

## 🔗 Integrasi melalui IAM Registry

Developer MCP cukup mengembangkan servernya sendiri dan mendaftarkannya melalui pengelolaan aplikasi IAM. Tidak perlu membuka, meng-clone, atau mengubah repository `assistant.api`.

1. Siapkan `capability_manifest`, `classifier_prompt`, `domain_rules`, dan deskripsi tool.
2. Minta administrator IAM membuat aplikasi dengan **Type = Mcp**, **Status = Active**, key yang sama dengan `ServerKey` manifest, deskripsi kemampuan, dan **McpEndpointUrl** yang dapat dijangkau assistant.
3. Berikan permission MCP kepada user/role yang sesuai; atur relasi frontend bila diperlukan.
4. Selaraskan autentikasi server dengan administrator platform melalui secret management.
5. Uji pilihan MCP manual dan routing otomatis melalui aplikasi pengguna.

Registry IAM bersumber dari tabel `apps` dan dibaca melalui `GET /iam-agent/mcp-servers/active`; jangan membuat tabel `mcp_servers` atau mendaftarkan endpoint melalui `Mcp.Servers` pada konfigurasi assistant.

Discovery dilakukan saat runtime dan dapat tertunda oleh cache: registri sekitar 5 menit dan profil manifest sekitar 10 menit. Registrasi MCP yang mengikuti kontrak yang didukung tidak memerlukan rebuild atau restart rutin assistant. Autentikasi dengan skema baru dapat membutuhkan konfigurasi platform oleh administrator.

Lihat [Langkah 7 panduan](PANDUAN_PEMBUATAN_MCP.md#langkah-7-registrasi-mcp-melalui-iam) dan [pengembangan dengan AI agent](PANDUAN_PEMBUATAN_MCP.md#pengembangan-dengan-ai-agent).

---

## 🔒 Standar Keamanan & Best Practices

1. **Pemisahan Kredensial Sensitif**:
   - `appsettings.json` hanya berisi template & placeholder env var (`${ENV_VAR:fallback}`).
   - Kredensial lokal (API Key, Connection String DB) **WAJIB** disimpan di `appsettings.Development.json`.
   - File `appsettings.Development.json` sudah tercatat di `.gitignore` dan tidak akan terkirim ke repository git.
   - Tersedia file contoh `appsettings.Development.json.example` untuk memudahkan setup pertama kali.

2. **Autentikasi Header API Key**:
   - Server MCP memvalidasi header API Key jika `Mcp:ApiKey` dikonfigurasi.
   - Mendukung standar header: `X-MCP-Key` (standar Satu APBN), `x-api-key`, `Authorization: Bearer <key>`.
   - Endpoint `/healthz` tetap terbuka untuk health probe container tanpa membocorkan data.

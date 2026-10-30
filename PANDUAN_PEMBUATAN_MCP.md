# Panduan Lengkap Pembuatan MCP Server — Satu APBN

Dokumen ini adalah panduan teknis **langkah demi langkah (step-by-step)** bagi software engineer / programmer yang akan mengembangkan **MCP (Model Context Protocol) Server baru** untuk ekosistem **Satu APBN**.

---

## 📑 Daftar Isi
1. [Arsitektur & Konsep Dasar MCP](#1-arsitektur--konsep-dasar-mcp)
2. [Prasyarat Pengembangan](#2-prasyarat-pengembangan)
3. [Langkah 1: Inisialisasi Project dengan `clone.js`](#langkah-1-inisialisasi-project-dengan-clonejs)
4. [Langkah 2: Konfigurasi & Keamanan Kredensial](#langkah-2-konfigurasi--keamanan-kredensial)
5. [Langkah 3: Mengembangkan MCP Tools](#langkah-3-mengembangkan-mcp-tools)
6. [Langkah 4: Mengembangkan Prompts (Classifier, Domain Rules, & Capability Manifest)](#langkah-4-mengembangkan-prompts-classifier-domain-rules--capability-manifest)
7. [Langkah 5: Integrasi Sumber Data (Database / API)](#langkah-5-integrasi-sumber-data-database--api)
8. [Langkah 6: Pengujian Mandiri (Lokal)](#langkah-6-pengujian-mandiri-lokal)
9. [Langkah 7: Registrasi MCP melalui IAM](#langkah-7-registrasi-mcp-melalui-iam)
10. [Langkah 8: Deployment Container (Docker / Kubernetes)](#langkah-8-deployment-container-docker--kubernetes)
11. [Checklist Kualitas Sebelum Pull Request](#checklist-kualitas-sebelum-pull-request)
12. [Pengembangan dengan AI Agent](#pengembangan-dengan-ai-agent)

---

## 1. Arsitektur & Konsep Dasar MCP

MCP (Model Context Protocol) adalah standar terbuka yang memungkinkan LLM (Language Model) berinteraksi secara aman dengan data, sistem bisnis, dan API eksternal.

Dalam arsitektur **Satu APBN**, MCP Server berfungsi sebagai:
1. **Penyedia Tool Spesifik Domain**: Melayani query bisnis, kalkulasi keuangan, atau pengambilan data tabular.
2. **Kemandirian Domain**: Setiap domain bisnis (Debt, Anggaran, Pajak, Aset, HR, EIS) berada pada service MCP terpisah dan independen.
3. **Transport HTTP/SSE**: Protokol standar Satu APBN untuk komunikasi terdistribusi dengan `assistant.api` (handshake SSE dan pengiriman JSON-RPC ke alamat POST yang diumumkan server; prefix mengikuti gateway).
4. **Desentralisasi Routing Otonom**: Metadata perutean didefinisikan sendiri oleh masing-masing server MCP melalui prompt `capability_manifest`, sehingga penambahan domain baru **sama sekali tidak memerlukan modifikasi kode pada `assistant.api`**.

```mermaid
flowchart LR
    User[Pengguna / Frontend] --> AssistantAPI[assistant.api]
    AssistantAPI -- "HTTP/SSE (GET /mcp/sse, POST /mcp)" --> McpServer[Custom MCP Server]
    McpServer -- "EF Core / Dapper / HTTP" --> DataSource[(Database / API Domain)]
```

---

## 2. Prasyarat Pengembangan

Pastikan tools berikut sudah terpasang di komputer pengembangan Anda:
- **.NET 10 SDK**: [Download .NET 10](https://dotnet.microsoft.com/download)
- **Node.js (v18+)**: Untuk menjalankan script automasi `clone.js`.
- **Git**
- **IDE/Editor**: Visual Studio, VS Code, JetBrains Rider, dsb.
- **cURL** atau REST Client untuk pengujian endpoint HTTP.

---

## Pengembangan dengan AI Agent

Penggunaan AI agent bersifat opsional. Pada repository ini tersedia skill [`mcp-developer`](.agents/skills/mcp-developer/SKILL.md) di `.agents/skills/mcp-developer/SKILL.md`. Skill mengarahkan agent mengikuti template dan panduan ini untuk scaffolding, tools/prompts, capability manifest, keamanan konfigurasi, pengujian, serta registrasi IAM.

Buka repository template atau project MCP hasil clone pada coding agent yang mendukung skills, lalu gunakan instruksi seperti:

```text
Gunakan $mcp-developer untuk membuat project pr-budget.mcp dari starter.mcp
pada port 5171. Domainnya realisasi anggaran dan key IAM-nya budget.
Gunakan sumber data yang saya berikan dan jangan membuat data dummy.
```

Untuk project yang sudah ada:

```text
Gunakan $mcp-developer untuk menambahkan tool pada pr-budget.mcp.
Periksa implementasi yang ada, sesuaikan prompt dan capability_manifest,
lalu jalankan build serta pemeriksaan yang relevan.
```

Nama tool, sumber data, dan aturan bisnis tetap harus sesuai kebutuhan nyata. Jangan memberikan credential dalam prompt; gunakan konfigurasi lokal yang di-ignore atau secret management.

### Ketersediaan skill pada project hasil clone

Skill disimpan di dalam template pada `.agents/skills/mcp-developer/SKILL.md`. `clone.js` menyalin folder `.agents`, instruksi `AGENTS.md`, dan panduan ini ke project baru. Seluruh referensi skill mengarah ke file lokal project; programmer tidak perlu meng-clone workspace Satu APBN.

Pada repository hasil clone, gunakan skill untuk mengembangkan project yang sudah ada. `clone.js` sengaja tidak disertakan pada hasil clone; buat project baru lain dari repository template asal. Jika agent belum mendeteksi skill secara otomatis, minta agent membaca `.agents/skills/mcp-developer/SKILL.md` langsung.

Skill tidak menggantikan registrasi dan pemberian akses melalui IAM pada [Langkah 7](#langkah-7-registrasi-mcp-melalui-iam). Developer MCP tetap tidak perlu mengubah repository `assistant.api`. Hasil pekerjaan agent perlu ditinjau, dan klaim build maupun pengujian harus didukung hasil pemeriksaan yang benar-benar dijalankan.

---

## Langkah 1: Inisialisasi Project dengan `clone.js`

Jangan membuat project dari folder kosong. Gunakan script automasi yang ada di `starter.mcp`:

1. Buka terminal dan masuk ke folder `starter.mcp`:
   ```bash
   cd "/Users/erickharmawan/Documents/GitHub/Satu APBN/starter.mcp"
   ```

2. Jalankan script `clone.js` dengan menyertakan **nama project** (kebab-case) dan **port alokasi**:
   ```bash
   # Format: node clone.js <nama-mcp> [port]
   node clone.js pr-budget 5171
   ```

3. Script `clone.js` akan secara otomatis:
   - Membuat folder baru `../pr-budget.mcp/`.
   - Mengubah nama file `.csproj`, `Tool.cs`, dan `Prompts.cs`.
   - Mengganti namespace C# menjadi `pr_budget_mcp`.
   - Menyesuaikan nomor port pada `Program.cs`, `launchSettings.json`, dan `Dockerfile`.
   - Menyesuaikan isi prompt `capability_manifest`, `classifier_prompt`, dan `domain_rules` dengan nama domain baru.
   - Mengabaikan file kredensial development agar tidak ter-commit ke git.
   - Membersihkan build artifacts (`bin/`, `obj/`, `.git/`, `clone.js`).

4. Masuk ke folder project baru Anda:
   ```bash
   cd ../pr-budget.mcp
   ```

---

## Langkah 2: Konfigurasi & Keamanan Kredensial

Satu APBN menerapkan prinsip **Zero Secret in Git**:

### 1. `appsettings.json` (Template Production)
Hanya memuat placeholder environment variable. Jangan pernah menulis password atau API key hardcoded di sini:
```json
{
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft.AspNetCore": "Warning"
    }
  },
  "Mcp": {
    "ServerName": "pr-budget-mcp",
    "ServerVersion": "1.0.0",
    "ApiKey": "${MCP_API_KEY}",
    "Port": "5171"
  }
}
```

### 2. `appsettings.Development.json` (Lokal & Sensitif)
File ini digunakan untuk menyimpan string koneksi dan API Key development lokal:
```json
{
  "Logging": {
    "LogLevel": {
      "Default": "Debug",
      "Microsoft.AspNetCore": "Information"
    }
  },
  "ConnectionStrings": {
    "DefaultConnection": "Server=10.x.x.x,1433;Database=DB_BUDGET;User Id=usr;Password=pass;TrustServerCertificate=True;"
  },
  "Mcp": {
    "ApiKey": "${MCP_API_KEY}"
  }
}
```
> [!IMPORTANT]
> Pastikan file `appsettings.Development.json` sudah terdaftar di `.gitignore`. Jangan pernah menjalankan `git add -f appsettings.Development.json`.

---

## Langkah 3: Mengembangkan MCP Tools

Tool adalah fungsi yang dieksekusi oleh LLM ketika menerima pertanyaan pengguna.

Buka file di folder `Tools/` (contoh: `Tools/PrBudgetTool.cs`).

### Aturan Wajib Penulisan Tool:
1. Class harus memiliki atribut `[McpServerToolType]`.
2. Method harus memiliki atribut `[McpServerTool(Name = "nama_tool_snake_case")]`.
3. Gunakan `[Description("...")]` pada class, method, dan **setiap parameter**. Deskripsi ini yang dibaca oleh LLM untuk menentukan apakah tool cocok dengan pertanyaan pengguna.
4. Lakukan validasi parameter secara defensif.
5. Kembalikan data dalam format **Markdown** (untuk kemudahan display pengguna) atau **JSON** terstruktur.
6. **Zero Dummy Data**: Jika data kosong atau tidak ditemukan, laporkan apa adanya; jangan mengarang data dummy.

### Contoh Implementasi Tool:
```csharp
using System.ComponentModel;
using ModelContextProtocol.Server;
using Microsoft.EntityFrameworkCore;
using pr_budget_mcp.Data;

namespace pr_budget_mcp.Tools;

[McpServerToolType]
public class PrBudgetTool(AppDbContext dbContext)
{
    [McpServerTool(Name = "get_realisasi_anggaran")]
    [Description("Mengambil data realisasi dan pagu anggaran kementerian/lembaga berdasarkan tahun anggaran dan kode satker.")]
    public async Task<string> GetRealisasiAnggaran(
        [Description("Tahun anggaran 4 digit (contoh: 2024, 2025)")] int tahun,
        [Description("Kode Kementerian/Lembaga 3 digit (contoh: '015' untuk Kemenkeu)")] string kodeKl,
        [Description("Format output: 'markdown' atau 'json' (default: markdown)")] string format = "markdown")
    {
        // 1. Validasi Input
        if (tahun < 2000 || tahun > 2100)
            return "Tahun anggaran tidak valid.";

        if (string.IsNullOrWhiteSpace(kodeKl))
            return "Kode K/L tidak boleh kosong.";

        // 2. Query Data
        var data = await dbContext.RealisasiAnggaran
            .Where(r => r.Tahun == tahun && r.KodeKl == kodeKl)
            .OrderByDescending(r => r.NilaiPagu)
            .Take(10)
            .ToListAsync();

        if (data.Count == 0)
        {
            return $"Tidak ditemukan data realisasi anggaran untuk K/L {kodeKl} pada tahun {tahun}.";
        }

        // 3. Format Output
        if (format.Equals("json", StringComparison.OrdinalIgnoreCase))
        {
            return System.Text.Json.JsonSerializer.Serialize(data);
        }

        // Format Markdown Tabular
        var sb = new System.Text.StringBuilder();
        sb.AppendLine($"### Realisasi Anggaran K/L {kodeKl} - Tahun {tahun}\n");
        sb.AppendLine("| Program | Pagu (Rp) | Realisasi (Rp) | % Realisasi |");
        sb.AppendLine("|---|---:|---:|---:|");

        foreach (var item in data)
        {
            decimal? persen = item.NilaiPagu > 0 ? (item.NilaiRealisasi / item.NilaiPagu) * 100m : null;
            var persenText = persen.HasValue ? $"{persen.Value:F2}%" : "-";
            sb.AppendLine($"| {item.NamaProgram} | Rp {item.NilaiPagu:N0} | Rp {item.NilaiRealisasi:N0} | {persenText} |");
        }

        return sb.ToString();
    }
}
```

---

## Langkah 4: Mengembangkan Prompts (Classifier, Domain Rules, & Capability Manifest)

Asisten Satu APBN mengekstrak kecerdasan domain melalui **MCP Prompts**.

Buka file di folder `Prompts/` (contoh: `Prompts/PrBudgetPrompts.cs`):

```csharp
using System.ComponentModel;
using ModelContextProtocol.Server;

namespace pr_budget_mcp.Prompts;

[McpServerPromptType]
public class PrBudgetPrompts
{
    // 1. CLASSIFIER PROMPT (Wajib)
    // Digunakan router Assistant API untuk memetakan intent pertanyaan ke tool MCP yang tepat
    [McpServerPrompt(Name = "classifier_prompt")]
    [Description("Prompt instruksi untuk intent classification, pemetaan tool, dan ekstraksi parameter")]
    public string GetClassifierPrompt()
    {
        return """
        Anda adalah asisten klasifikasi intent untuk Satu APBN - Domain Anggaran & Pagu (Budget).
        Tugas Anda adalah memetakan pertanyaan pengguna ke tool MCP yang tersedia.

        DAFTAR TOOL:
        1. get_realisasi_anggaran(tahun [int], kodeKl [string], format [string?])
           - Gunakan untuk pertanyaan seputar realisasi, penyerapan, atau sisa anggaran K/L.

        ATURAN EKSTRAKSI:
        - Jika tahun tidak disebutkan secara eksplisit oleh pengguna, gunakan tahun berjalan (2025/2026).
        - Ekstrak kode K/L atau nama instansi menjadi kode 3 digit (contoh: Kemenkeu -> '015', Kemendikbud -> '023').

        FORMAT OUTPUT (JSON ONLY):
        {
          "tool": "get_realisasi_anggaran",
          "arguments": {
            "tahun": 2025,
            "kodeKl": "015",
            "format": "markdown"
          }
        }
        """;
    }

    // 2. DOMAIN RULES (Direkomendasikan)
    // Panduan penyajian data dan aturan nominal untuk domain ini
    [McpServerPrompt(Name = "domain_rules")]
    [Description("Aturan spesifik domain anggaran mengenai pembulatan dan skala nominal")]
    public string GetDomainRules()
    {
        return """
        ATURAN DOMAIN ANGGARAN:
        1. Sajikan data menggunakan tabel markdown yang rapi.
        2. Tuliskan nominal dalam Rupiah penuh dengan pemisah ribuan (Rp 1.500.000.000) atau dalam Triliun/Miliar (Rp 1,5 Triliun) untuk ringkasan eksekutif.
        3. Zero Dummy Data: Jangan mengarang angka anggaran jika data tidak ditemukan di database.
        """;
    }

    // 3. CAPABILITY MANIFEST (Wajib untuk Dynamic Routing)
    // Profil routing independen yang dibaca otomatis oleh assistant.api via protokol MCP
    [McpServerPrompt(Name = "capability_manifest")]
    [Description("Manifest profil kapabilitas routing dinamis untuk Domain Anggaran")]
    public string GetCapabilityManifest()
    {
        return """
        {
          "ServerKey": "budget",
          "RouterDescription": "- \"budget\": Untuk pertanyaan terkait anggaran, pagu K/L, alokasi APBN, penyerapan/realisasi belanja, dan sisa anggaran instansi pemerintah.",
          "Aliases": ["Budget MCP", "budget", "pr-budget", "anggaran", "pr-budget.mcp", "budget mcp"],
          "RoutingHints": [
            { "Phrase": "realisasi anggaran", "Weight": 10 },
            { "Phrase": "penyerapan anggaran", "Weight": 10 },
            { "Phrase": "pagu anggaran", "Weight": 10 },
            { "Phrase": "alokasi anggaran", "Weight": 10 },
            { "Phrase": "sisa anggaran", "Weight": 10 },
            { "Phrase": "anggaran kemenkeu", "Weight": 8 },
            { "Phrase": "anggaran kementerian", "Weight": 8 },
            { "Phrase": "anggaran", "Weight": 5 },
            { "Phrase": "pagu", "Weight": 5 }
          ],
          "PagePathRules": [
            { "Contains": "budget", "Priority": 80 },
            { "Contains": "anggaran", "Priority": 80 }
          ],
          "IcaHints": [
            "anggaran", "pagu", "realisasi", "penyerapan", "belanja"
          ],
          "ClarificationGroup": null,
          "ClarificationLabel": null,
          "ClarificationOrder": 0,
          "SourceLabel": "Database Anggaran",
          "AgentDomainName": "Pengelolaan Anggaran (Budget)",
          "ScopeGuard": "\n\nCRITICAL DIRECTIVE (STRICT BUDGET MODE):\n1. Anda sedang dikonfigurasi dalam mode sektor khusus: **Budget MCP (Sistem Anggaran)**.\n2. Anda HANYA diizinkan menjawab pertanyaan yang berkaitan dengan data alokasi pagu, realisasi anggaran, dan penyerapan belanja K/L.\n3. Jika pengguna menanyakan hal di luar topik tersebut, tolak secara sopan dan jelaskan batasan domain Anda.",
          "ToolNamePatterns": ["get_realisasi_anggaran"]
        }
        """;
    }
}
```

---

## Langkah 5: Integrasi Sumber Data (Database / API)

Daftarkan service sumber data di method `RegisterServices` pada `Program.cs`.

### Pilihan A: Database SQL Server / Data Warehouse
1. Tambahkan package:
   ```bash
   dotnet add package Microsoft.EntityFrameworkCore.SqlServer
   ```
2. Daftarkan di `Program.cs`:
   ```csharp
   static void RegisterServices(IServiceCollection services, IConfiguration configuration)
   {
       var rawConn = configuration.GetConnectionString("DefaultConnection") ?? string.Empty;
       var connectionString = ResolveEnvVars(rawConn);

       services.AddDbContext<AppDbContext>(options =>
           options.UseSqlServer(connectionString, sqlOptions =>
           {
               sqlOptions.CommandTimeout(30);
               sqlOptions.EnableRetryOnFailure(3);
           }));
   }
   ```

### Pilihan B: Database PostgreSQL
1. Tambahkan package:
   ```bash
   dotnet add package Npgsql.EntityFrameworkCore.PostgreSQL
   ```
2. Daftarkan di `Program.cs`:
   ```csharp
   services.AddDbContext<AppDbContext>(options =>
       options.UseNpgsql(ResolveEnvVars(configuration.GetConnectionString("DefaultConnection") ?? "")));
   ```

### Pilihan C: External REST API / Microservice
```csharp
services.AddHttpClient("ExternalDataService", client =>
{
    var baseUrl = configuration["ExternalService:BaseUrl"] ?? "https://api.kemenkeu.go.id/";
    client.BaseAddress = new Uri(ResolveEnvVars(baseUrl));
    client.Timeout = TimeSpan.FromSeconds(15);
});
```

---

## Langkah 6: Pengujian Mandiri (Lokal)

Sebelum mengintegrasikan ke asisten, pastikan server MCP Anda dapat berjalan dengan baik.

### 1. Build Project
```bash
dotnet build
```
Pastikan kompilasi menghasilkan **0 Warning, 0 Error**.

### 2. Jalankan Server Mode HTTP
```bash
dotnet run --http
```
Log startup akan menampilkan:
```log
[INF] PrBudget MCP Server (HTTP mode) running on:
[INF]   → Local:   http://localhost:5171/mcp
[INF]   → Health:  http://localhost:5171/healthz
[INF]   → Network: http://0.0.0.0:5171/mcp
```

### 3. Uji Endpoint Health Check
Buka terminal baru:
```bash
curl -i http://localhost:5171/healthz
```
*Respons yang diharapkan:* `HTTP/1.1 200 OK` dengan teks `Healthy`.

### 4. Uji Autentikasi API Key
- **Tanpa Header Key (Harus Ditolak 401)**:
  ```bash
  curl -i http://localhost:5171/mcp
  ```
  *Respons yang diharapkan:* `HTTP/1.1 401 Unauthorized: Invalid MCP Api Key`.

- **Dengan Header Key (Harus Diterima)**:
  ```bash
  curl -i -N -H "X-MCP-Key: ${MCP_API_KEY}" -H "Accept: text/event-stream" http://localhost:5171/mcp/sse
  ```
  *Respons yang diharapkan:* Autentikasi lolos dan koneksi SSE dibuka. Gunakan klien MCP untuk `initialize`, `tools/list`, dan `prompts/get`; GET biasa belum membuktikan eksekusi JSON-RPC berhasil. Pastikan `MCP_API_KEY` telah diisi secara lokal tanpa mencetak nilainya.

---

## Langkah 7: Registrasi MCP melalui IAM

Developer MCP tidak perlu membuka, meng-clone, atau mengubah repository `assistant.api`. Registrasi endpoint dan pemberian akses dilakukan melalui IAM untuk lingkungan lokal, staging, maupun production.

### 1. Siapkan server dan metadata domain

- Jalankan dan uji MCP Anda sendiri. Pastikan `/healthz`, transport MCP, autentikasi, `tools/list`, dan `prompts/get` berfungsi.
- Sediakan prompt `capability_manifest`, `classifier_prompt`, dan `domain_rules` sesuai Langkah 4.
- Gunakan `ServerKey` yang sama dengan key aplikasi MCP di IAM, misalnya `budget`. Nama folder project dapat tetap `pr-budget.mcp`.
- Manifest mendeskripsikan kemampuan routing; manifest tidak memberikan permission pengguna dan tidak menggantikan otorisasi IAM.

### 2. Daftarkan aplikasi melalui pengelolaan aplikasi IAM

Minta administrator IAM membuat aplikasi dengan field berikut melalui portal administrasi IAM atau API pengelolaan aplikasi yang sudah tersedia:

| Field | Nilai/petunjuk |
|---|---|
| Key | `budget`; unik dan sama dengan `ServerKey` manifest |
| Nama | Nama layanan yang menjelaskan domain |
| Tipe | `Mcp` |
| Status | `Active` |
| Deskripsi | Cakupan kemampuan dan batas domain, bukan sekadar nama layanan |
| MCP Endpoint URL | Alamat MCP yang dapat dijangkau jaringan assistant, misalnya `http://pr-budget-service:5171/mcp` |

IAM menyimpan aplikasi pada tabel `apps`, bukan tabel `mcp_servers`. Jangan melakukan INSERT SQL manual berdasarkan contoh skema: gunakan alur pengelolaan IAM agar validasi, relasi, dan audit tetap dijalankan.

Alamat `localhost` hanya sesuai bila assistant dan MCP berjalan pada host/network namespace yang sama. Pada container atau cluster, gunakan DNS Service/gateway yang dapat diakses assistant. Cocokkan prefix endpoint dan route SSE dengan konfigurasi gateway, lalu uji dari jaringan pemanggil.

### 3. Berikan permission dan selaraskan autentikasi

- Administrator memberikan akses MCP kepada user/role yang sesuai melalui policy IAM.
- Bila MCP ditautkan ke aplikasi frontend, atur relasi aplikasi tersebut melalui IAM sesuai kebutuhan penampilan/pemilihan modul.
- Koordinasikan service key dengan administrator platform melalui secret management. API key MCP berbeda dari API key provider LLM; jangan mencantumkan keduanya dalam dokumen, kode, atau Git.
- MCP dengan skema autentikasi baru, misalnya penerusan token pengguna, dapat membutuhkan penyesuaian konfigurasi platform oleh administrator. Ini bukan langkah mengubah repository assistant oleh developer MCP.

### 4. Biarkan discovery runtime membaca registrasi

Assistant mengambil daftar aplikasi MCP aktif melalui `GET /iam-agent/mcp-servers/active`. Pada pemuatan/penyegaran profil routing, assistant menghubungi endpoint MCP dan membaca prompt `capability_manifest`. Metadata tool diambil melalui protokol MCP; prompt `classifier_prompt` dan `domain_rules` digunakan pada alur pemrosesan pertanyaan.

Registrasi MCP yang mengikuti kontrak yang sudah didukung tidak memerlukan perubahan kode atau rebuild assistant. Discovery tidak selalu langsung: kode saat panduan ini diperbarui menggunakan cache registri sekitar 5 menit dan profil manifest sekitar 10 menit. Penyegaran berlangsung saat data diminta; kombinasi cache dan gangguan jaringan dapat menunda keterbacaan lebih lama. Restart bukan prasyarat registrasi rutin.

### 5. Verifikasi melalui aplikasi pengguna

1. Login menggunakan user yang telah mendapat akses MCP.
2. Periksa apakah MCP tersedia untuk dipilih di aplikasi.
3. Pilih MCP secara manual dan kirim pertanyaan dalam cakupan domain untuk menguji tool.
4. Uji mode otomatis menggunakan frasa spesifik dari `RoutingHints`; pastikan domain yang dipilih benar.
5. Uji pengguna tanpa permission dan data kosong: akses harus ditolak sesuai aturan, dan hasil kosong tidak boleh diganti angka buatan.

Jika belum terdeteksi, periksa status aplikasi, kesamaan key, permission, konektivitas, API key, JSON manifest, dan waktu cache bersama administrator. Developer cukup memperbaiki server MCP atau metadata IAM yang menjadi tanggung jawabnya.

---

## Langkah 8: Deployment Container (Docker / Kubernetes)

File `Dockerfile` multi-stage sudah disediakan:

### 1. Build Image Docker
```bash
docker build -t satuapbn/pr-budget.mcp:latest .
```

### 2. Jalankan Container
```bash
docker run -d -p 5171:5171 \
  -e MCP_API_KEY \
  -e ConnectionStrings__DefaultConnection="Server=sql-prod;Database=DB_BUDGET;..." \
  --name pr-budget-mcp satuapbn/pr-budget.mcp:latest
```

### 3. Kubernetes / OpenShift Liveness & Readiness Probe
Konfigurasikan probe pada file `deployment.yaml`:
```yaml
livenessProbe:
  httpGet:
    path: /healthz
    port: 5171
  initialDelaySeconds: 5
  periodSeconds: 10
readinessProbe:
  httpGet:
    path: /healthz
    port: 5171
  initialDelaySeconds: 3
  periodSeconds: 5
```

---

## Checklist Kualitas Sebelum Pull Request

Sebelum membuat PR atau menggabungkan kode ke branch utama, lakukan verifikasi:

- [ ] Kode dicompile dengan `dotnet build` tanpa warning atau error.
- [ ] Port yang dikonfigurasi unik dan tidak bentrok dengan service lokal lain yang sedang aktif.
- [ ] `appsettings.Development.json` **TIDAK** ter-commit ke git (`git status` bersih).
- [ ] Tool memiliki parameter `[Description]` yang jelas dan lengkap.
- [ ] Prompts (`classifier_prompt`, `domain_rules`, dan `capability_manifest`) sudah didefinisikan dengan instruksi domain yang tepat.
- [ ] Format `capability_manifest` valid JSON dan memuat `ServerKey`, `RouterDescription`, `RoutingHints`, `PagePathRules`, `ScopeGuard`, dan `ToolNamePatterns`.
- [ ] Endpoint `/healthz` merespons `200 OK`.
- [ ] Autentikasi header `X-MCP-Key` berhasil memvalidasi request.
- [ ] Format respons mematuhi prinsip **Zero Dummy Data**.

- [ ] Aplikasi bertipe `Mcp` terdaftar aktif di IAM dengan endpoint yang dapat dijangkau.
- [ ] Key IAM sesuai `ServerKey` manifest dan permission pengguna telah diverifikasi.
- [ ] Registrasi tidak memerlukan perubahan repository `assistant.api`.

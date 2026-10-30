---
name: mcp-developer
description: Membuat atau mengembangkan MCP server .NET dalam ekosistem Satu APBN menggunakan starter.mcp, termasuk tools, prompts, capability manifest, integrasi sumber data, dan registrasi IAM. Gunakan untuk pekerjaan MCP domain; bukan untuk membangun frontend atau mengubah orkestrator assistant.api.
---

# MCP Developer — Satu APBN

Bangun MCP domain yang dapat ditemukan melalui IAM dan dipakai assistant melalui kontrak MCP yang tersedia. Skill ini disertakan dalam repository template dan hasil clone agar dapat digunakan tanpa workspace induk. Perubahan domain dimiliki server MCP, bukan ditanamkan ke orkestrator assistant.

## Referensi dan konteks

Path relatif berikut dihitung dari direktori skill ini:

- [Panduan pembuatan MCP](../../../PANDUAN_PEMBUATAN_MCP.md): baca bagian sesuai pekerjaan; Langkah 1–2 untuk scaffolding/config, 3–5 untuk tool/prompt/data, 6 untuk pengujian, 7 untuk IAM, dan 8 untuk container.
- [README template](../../../README.md): struktur, cara menjalankan, dan pilihan sumber data.
- Script `clone.js` pada root template: baca saat scaffolding; file ini tidak disertakan dalam hasil clone.
- [Program.cs template](../../../Program.cs) dan [prompt template](../../../Prompts/StarterPrompts.cs): kontrak transport, konfigurasi, dan manifest.
- [Kebijakan Zero Dummy Data](../../rules/no-dummy-data.md): baca ketika mengolah hasil data dan fallback.

Root project berada tiga tingkat di atas direktori skill ini dan memuat `Program.cs`, `Prompts/`, serta panduan Markdown. Jangan mengandalkan workspace induk atau path absolut komputer pembuat skill. Baca `AGENTS.md` yang berlaku pada root dan project tujuan. Cocokkan panduan dengan kode aktual bila keduanya berbeda, lalu jelaskan perbedaan yang memengaruhi tugas.

## Membuat atau mengubah server

Untuk project baru, gunakan `node clone.js <nama-kebab-case> [port]` dari root repository template yang masih memiliki `clone.js`. File ini sengaja dihapus pada hasil clone; jika file tidak tersedia, perlakukan project sebagai MCP yang sudah ada, bukan template untuk clone ulang. Tentukan nama, domain, key IAM, dan port dari permintaan serta konvensi project terkait. Periksa target belum ada sebelum menjalankan clone; jangan menimpa project. Untuk project yang sudah ada, lanjutkan implementasinya tanpa clone ulang atau mengganti arsitekturnya.

Inspeksi hasil clone sebelum mengubahnya. Nama folder, namespace, nama class, dan `ServerKey` tidak selalu identik; pilih satu key kanonis untuk registrasi dan manifest. Sesuaikan namespace, port, deskripsi, dan contoh prompt dengan domain sebenarnya.

- Tool memakai `[McpServerToolType]`, `[McpServerTool(Name = "snake_case")]`, serta deskripsi method dan parameter yang jelas. Metadata harus sesuai fungsi dan argumen yang benar-benar diimplementasikan.
- Daftarkan service sumber data melalui DI yang tersedia. Gunakan data database/API nyata; jangan menambahkan dependency database yang tidak dibutuhkan domain.
- Validasi parameter dan propagasikan cancellation bila didukung. Batasi hasil, timeout, dan akses sumber data sesuai operasi. Untuk SQL dinamis, gunakan pembatasan read-only dan validasi query; jangan menganggap prompt LLM sebagai kontrol keamanan.
- Data tidak tersedia harus tetap `null`, `undefined`, atau `[]` pada kontrak yang sesuai. Tampilkan `-` atau informasi kosong di output presentasi; jangan mengubah data hilang atau pembagian tak valid menjadi angka pengganti.

## Opsi SQL dinamis

SQL dinamis adalah kemampuan **opsional**, bukan fitur bawaan wajib setiap MCP. Gunakan hanya ketika kebutuhan tool memang menerima SQL dari pengguna/LLM. Untuk REST API, kalkulasi, atau query EF Core/SQL dengan struktur tetap, jangan menambahkan `execute_query`, sanitizer SQL, atau dependency database hanya untuk melengkapi template.

Bila SQL dinamis diperlukan:

- Periksa apakah project sudah memiliki validator. Gunakan atau perluas validator tersebut; jika belum ada, sediakan `Services/QuerySanitizerService.cs` pada project MCP tujuan dan daftarkan melalui DI di `RegisterServices`. Pastikan jalur eksekusi tool memvalidasi query sebelum mengirimkannya ke database, termasuk jalur retry.
- Pisahkan pemeriksaan SQL umum dari aturan domain. Sanitizer Debt/EIS dapat menjadi referensi implementasi, bukan salinan universal. Aturan seperti `TYPE_AS_OF`, kolom/view Debt, atau klasifikasi transaksi tetap dimiliki MCP domain terkait.
- Untuk tool analitik read-only, batasi ke satu statement baca sesuai dialek yang didukung; tolak operasi tulis/DDL, `SELECT INTO`, eksekusi prosedur, dan akses objek di luar allowlist. Gunakan parameter database untuk nilai filter; nama objek yang dinamis harus diverifikasi terhadap allowlist.
- Pemeriksaan keyword/regex saja tidak membuktikan SQL aman. Gunakan parsing yang memahami dialek bila dibutuhkan dan tetap terapkan akun database read-only dengan hak minimum, batas hasil yang benar-benar ditegakkan, timeout, serta cancellation. Jangan mengeksekusi query bila validasi gagal atau belum tersedia.
- Tambahkan pengujian validator dan jalur tool: query baca yang diizinkan, multi-statement, operasi tulis/DDL, akses objek di luar izin, variasi casing/whitespace, serta hasil kosong. Pengujian penolakan tidak perlu mengirim query berbahaya ke database nyata.

Jelaskan pada hasil pekerjaan apakah opsi SQL dinamis diaktifkan dan kontrol yang diterapkan. Menambahkan panduan opsi ini tidak berarti `starter.mcp` sudah memiliki file sanitizer atau tool SQL; verifikasi isi project sebelum menyatakan fitur tersedia.

## Kontrak metadata domain

Sediakan tiga prompt melalui `[McpServerPromptType]` dan `[McpServerPrompt]`:

- `capability_manifest`: profil routing JSON yang dimiliki domain.
- `classifier_prompt`: instruksi pemilihan tool dan ekstraksi argumen.
- `domain_rules`: aturan bisnis, skala/satuan, penyajian hasil, dan batas domain.

Gunakan skema manifest pada prompt template, bukan skema baru. Isi `ServerKey`, `RouterDescription`, `Aliases`, `RoutingHints`, `PagePathRules`, `IcaHints`, field klarifikasi bila relevan, `SourceLabel`, `AgentDomainName`, `ScopeGuard`, dan `ToolNamePatterns`. Pertahankan key yang sama dengan aplikasi IAM. Pilih frasa spesifik agar tidak mengambil alih domain tetangga; bobot routing bukan angka bisnis.

Pastikan JSON hasil prompt dapat diparse. Tool yang dirujuk prompt/pattern harus tersedia. Jangan membuat deskripsi yang menjanjikan data atau kemampuan yang belum ada. Manifest membantu routing dan pembatasan jawaban; otorisasi tetap dilakukan oleh IAM dan kontrol sumber data.

## Opsi hint pertanyaan lanjutan per MCP

Saat pengguna meminta saran pertanyaan lanjutan, tempatkan pengetahuan saran pada MCP domain masing-masing, bukan daftar pertanyaan hardcoded berdasarkan keyword di `LlmService`. Hint adalah pertanyaan yang dapat diajukan, bukan angka atau klaim hasil bisnis.

Sebelum menambahkan metadata, periksa kontrak yang benar-benar dibaca assistant. Saat skill ini diperbarui, `GenerateFollowUpSuggestionsAsync` masih memakai aturan keyword hardcoded dan fallback LLM; belum ada pembaca prompt hint per MCP. Jangan menjanjikan prompt baru otomatis tampil di UI atau menyisipkan field manifest yang belum didukung lalu menganggap integrasi selesai.

Untuk pengembangan kontrak ini, gunakan prompt opsional `follow_up_hints` dengan hasil JSON berupa array string pertanyaan. Ini adalah kontrak usulan sampai pembaca generiknya di assistant tersedia. Sediakan hanya hint yang dapat dijawab oleh tool dan sumber data MCP tersebut; server tanpa hint boleh mengembalikan `[]`. Tidak perlu menambahkan kemampuan SQL dinamis untuk menyediakan hint.

- Sesuaikan pertanyaan dengan domain, tool yang tersedia, pertanyaan pengguna, jawaban terakhir, dan filter yang masih berlaku. Bedakan hint pembuka yang bersifat umum dari pertanyaan lanjutan setelah jawaban tertentu.
- Hindari pertanyaan yang sudah dijawab, duplikasi, lintas domain tanpa pilihan pengguna, serta operasi yang tidak tersedia. Metadata hint bukan izin untuk melewati otorisasi atau memanggil tool otomatis.
- Jangan menanam tahun tetap seperti 2027 untuk pertanyaan yang seharusnya mengikuti periode percakapan. Gunakan pertanyaan tanpa tahun tetap atau periode yang benar-benar diberikan konteks; jangan mengasumsikan ketersediaan data historis/proyeksi.
- Jika tidak ada hint relevan atau pengambilan metadata gagal, gunakan `[]`; jangan membuat fallback yang menjanjikan fitur atau data yang tidak ada.

Bila tugas mencakup integrasi runtime, satu pembaca generik di assistant harus mengambil hint dari MCP yang benar-benar dipakai untuk menjawab dan sudah lolos otorisasi, memvalidasi JSON/string, membatasi jumlah/panjang, menghapus duplikasi, serta mengirim melalui kontrak SSE `suggestions` yang tersedia. Pada mode Auto, jangan memakai label Auto sebagai key MCP. Pada multi-domain, hint harus tetap terkait hasil domain yang digunakan. Gunakan timeout dan cancellation; kegagalan hint tidak boleh menggagalkan jawaban utama.

Perubahan runtime assistant merupakan pekerjaan platform terpisah dari implementasi MCP domain; kerjakan hanya bila masuk cakupan tugas. Setelah pembaca generik tersedia, MCP baru cukup menyediakan prompt yang sama tanpa menambah cabang per-domain di assistant. Verifikasi alur end-to-end dan pastikan pemilihan hint tetap melalui pemeriksaan akses normal. Jika pekerjaan hanya skill/panduan, laporkan bahwa UI belum berubah.

## Konfigurasi dan autentikasi

Jaga secret lokal dalam `appsettings.Development.json` atau secret store, dan production melalui environment/mounted secret. File tracked hanya memuat konfigurasi aman dan referensi environment tanpa fallback credential. Jangan mencetak key, token, connection string, atau nilai secret dari diff/log.

Verifikasi ignore **dan** status pelacakan Git: `.gitignore` tidak melepas file yang sudah tracked. Pastikan secret development juga tidak ikut Docker context atau publish bila pekerjaan menyentuh packaging. Periksa resolver placeholder pada kode; .NET tidak mengekspansi `${VAR}` otomatis untuk semua field.

Bedakan `Mcp.ApiKey` untuk akses server MCP dan API key provider LLM. Gunakan kontrak autentikasi platform yang sudah ada. Perubahan skema autentikasi perlu dikoordinasikan sebagai perubahan platform, bukan disamarkan sebagai registrasi domain biasa.

## Registrasi melalui IAM

Ikuti Langkah 7 panduan. Developer MCP tidak perlu membuka atau mengubah repository `assistant.api`, menambah `Mcp.Servers`, atau menambahkan keyword/tool hardcoded pada assistant untuk mendaftarkan domain baru.

Aplikasi IAM bertipe `Mcp` dan berstatus `Active` memuat key, nama, deskripsi kemampuan, serta `McpEndpointUrl`. Registry berasal dari aplikasi pada tabel `apps` dan diekspos melalui `GET /iam-agent/mcp-servers/active`; bukan tabel `mcp_servers`. Gunakan portal/API pengelolaan IAM yang tersedia, bukan INSERT SQL tebakan. Sesuaikan permission user/role serta relasi frontend jika diperlukan.

Jika tugas hanya implementasi server, siapkan rincian registrasi yang dapat ditinjau. Jangan mengubah IAM hidup, memberi akses pengguna, atau deploy tanpa cakupan izin pengguna. Registrasi dan discovery bukan bukti bahwa pengguna sudah memiliki akses.

Endpoint harus dapat dijangkau dari jaringan assistant. `localhost` dalam pod menunjuk ke pod tersebut. Cocokkan prefix gateway dan alamat POST yang diumumkan handshake SSE; jangan mengasumsikan POST selalu `/mcp` atau menggandakan prefix.

Jelaskan bahwa discovery berjalan saat runtime dan memakai cache. Verifikasi TTL pada implementasi jika diminta kepastian waktu; jangan menjanjikan penemuan seketika atau restart wajib. Protokol/auth baru dapat membutuhkan perubahan platform terpisah walaupun domain standar tidak memerlukan rebuild assistant.

## Verifikasi dan penyerahan

Jalankan `dotnet build` pada project yang berubah. Gunakan pemeriksaan yang relevan dengan perubahan: JSON manifest, kesesuaian tool/prompt, health, autentikasi, handshake, dan panggilan MCP metadata. GET biasa ke `/mcp` tidak membuktikan tool dapat dieksekusi.

Uji data kosong dan akses ditolak bila jalur tersebut berubah. Pakai metadata terlebih dahulu; panggil tool bisnis hanya bila sesuai cakupan tugas dan efek operasinya dipahami. Jangan menjalankan query produksi sekadar membuktikan server hidup.

Laporkan file/perilaku yang berubah, hasil verifikasi, serta kebutuhan registrasi atau secret yang belum tersedia. Bedakan build lokal, pengujian fixture, dan integrasi live yang benar-benar dilakukan. Jangan mengklaim IAM terdaftar atau deployment berhasil berdasarkan konfigurasi saja.

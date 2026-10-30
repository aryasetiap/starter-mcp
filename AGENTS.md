# Instruksi agent — MCP Satu APBN

Untuk scaffolding atau pengembangan MCP domain, baca skill lokal
[mcp-developer](.agents/skills/mcp-developer/SKILL.md) dan bagian yang relevan dari
[panduan pengembangan](PANDUAN_PEMBUATAN_MCP.md).

Skill dan referensinya disertakan dalam repository ini serta hasil `clone.js`.
Tidak diperlukan workspace induk atau repository `assistant.api`.

- Gunakan data sumber nyata. Data tidak tersedia harus tetap `null` atau `[]`;
  tampilkan `-` pada presentasi, bukan angka tiruan.
- Jangan menaruh credential pada file tracked, log, atau prompt percakapan.
- SQL dinamis dan hint pertanyaan lanjutan bersifat opsional; ikuti kontrol dan
  status dukungan runtime yang dijelaskan skill sebelum mengklaim fitur tersedia.
- Jangan mengubah konfigurasi assistant untuk mendaftarkan domain. Gunakan
  registrasi dan permission IAM sesuai cakupan tugas pengguna.

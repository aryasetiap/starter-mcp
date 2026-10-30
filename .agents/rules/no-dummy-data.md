# Strict Zero Dummy Data Policy

## ⚠️ KEBIJAKAN UTAMA: DILARANG MENGGUNAKAN DATA DUMMY
Aturan ini berlaku mutlak untuk semua agent dan seluruh layer kode di repositori ini (Backend .NET, Frontend Angular, API DTO, Service, Controller, dan Visualisasi Chart):

1. **DILARANG MENGARANG ANGKA**:
   - Dilarang membuat hardcoded array angka dummy (misal `[7.05, 7.18, 6.95, ...]`) untuk grafik atau metrik.
   - Dilarang membuat nilai fallback default palsu (misal `latestSbn = 6.92`, `latestUst = 4.72`, `latestIndon = 5.60`) saat query database/API tidak mengembalikan data.
   - Dilarang membuat daftar tanggal/periode dummy (misal `['Jan 25', 'Feb 25', ...]`) saat data riil kosong.

2. **PENANGANAN DATA KOSONG / OFFLINE**:
   - Jika query database mengembalikan 0 baris, atau kolom bernilai NULL, atau service offline:
     - Gunakan `null` atau `undefined` untuk nilai tunggal.
     - Gunakan array kosong `[]` untuk data deret waktu (series/dates).
   - Di layer UI / Angular Template:
     - Tampilkan tanda strip `-` atau indikator kosong jika nilai bernilai `null` atau `undefined`.
     - Jangan pernah menyembunyikan kekosongan data dengan menginjeksi angka tiruan.

3. **INTEGRITAS DATA KEUANGAN NEGARA**:
   - Dashboard APBN menyajikan data keuangan riil negara untuk pimpinan.
   - Angka fiktif/dummy yang tampil di dashboard dapat menyesatkan analisis eksekutif dan tidak dapat ditoleransi.

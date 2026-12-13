# docs.gowithdme.com

Situs panduan GoWithDME (statis, tanpa dependensi selain Python 3).

## Pakai
    python3 build.py                       # hasil di dist/
    python3 -m http.server 8000 -d dist    # buka http://localhost:8000

## Menambah halaman
1. Tulis isi di `content/<bagian>/<slug>.html` (HTML biasa, mulai dari paragraf; judul `<h2>`/`<h3>` otomatis jadi daftar isi).
2. Daftarkan di `NAV` dalam `build.py` (judul + deskripsi). Item dengan deskripsi `None` tampil di menu sebagai "segera".
3. Versi Inggris: tulis `content-en/<bagian>/<slug>.html`, daftarkan di `EN_NAV` (developer: `DEV_EN`).
4. `python3 build.py`. Build memeriksa tautan internal yang rusak.

Pintasan isi: `[[tip Judul]]teks[[/tip]]`, `[[note ...]]`, `[[warn ...]]`; langkah: `<ol class="steps">`; tabel dibungkus otomatis; contoh tombol/penanda: `<span class="ui btn|line|live|soon|next|feat">`.

## Deploy (GitHub Pages)
Repo baru > Settings > Pages > Source: **GitHub Actions**. Isi Custom domain `docs.gowithdme.com`.
DNS: `CNAME docs -> <username>.github.io`. Workflow `.github/workflows/deploy.yml` membangun dan menerbitkan tiap push ke `main`.

## Hak cipta dan lisensi
Seluruh hak dilindungi (© Kalfin Agus Setiawan · GoWithDME). Repo ini bukan sumber terbuka. Berkas penting:

| Berkas | Fungsi |
|---|---|
| `LICENSE` | Pemberitahuan hak cipta dan lisensi (ID + ringkasan EN). Disalin ke `/license.txt` |
| `THIRD-PARTY-NOTICES.md` | Font dan ikon pihak ketiga (SIL OFL, Lucide/ISC) |
| `CONTRIBUTING.md` | Syarat kontribusi: lisensi ke pemilik, pengalihan hak bila diminta |
| `content/hak-cipta/` | Tiga halaman publik: kepemilikan, lisensi docs dan aset, nama dan logo |
| `assets/brand/` | Logo resmi (SVG), ikon, gambar OG, semuanya bernotasi hak cipta |
| `assets/ss-*.webp` | Tangkapan layar dengan EXIF Copyright/Artist (piksel tidak berubah) |

Yang dibuat otomatis oleh `build.py` pada tiap halaman: `meta copyright/author`, `rel=license`, `tdm-reservation` + `tdm-policy`, JSON-LD (`copyrightHolder`, `license`, `dateModified`, breadcrumb), baris © di footer (juga tercetak). Di `dist/`: `/.well-known/tdmrep.json`, `/llms.txt`, `/license.txt`.

Tanggal "Diperbarui" tampil bila berkas konten diawali `<!--updated:YYYY-MM-DD-->`. Ubah tanggalnya tiap kali isi halaman berubah.


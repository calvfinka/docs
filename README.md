# docs.gowithdme.com

Situs panduan GoWithDME (statis, tanpa dependensi selain Python 3).

## Pakai
    python3 build.py                       # hasil di dist/
    python3 -m http.server 8000 -d dist    # buka http://localhost:8000

## Menambah halaman
1. Tulis isi di `content/<bagian>/<slug>.html` (HTML biasa, mulai dari paragraf; judul `<h2>`/`<h3>` otomatis jadi daftar isi).
2. Daftarkan di `NAV` dalam `build.py` (judul + deskripsi). Item dengan deskripsi `None` tampil di menu sebagai "segera".
3. `python3 build.py`. Build memeriksa tautan internal yang rusak.

Pintasan isi: `[[tip Judul]]teks[[/tip]]`, `[[note ...]]`, `[[warn ...]]`; langkah: `<ol class="steps">`; tabel dibungkus otomatis; contoh tombol/penanda: `<span class="ui btn|line|live|soon|next|feat">`.

## Deploy (GitHub Pages)
Repo baru > Settings > Pages > Source: **GitHub Actions**. Isi Custom domain `docs.gowithdme.com`.
DNS: `CNAME docs -> <username>.github.io`. Workflow `.github/workflows/deploy.yml` membangun dan menerbitkan tiap push ke `main`.

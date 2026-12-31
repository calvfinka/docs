#!/usr/bin/env python3
"""Membangun docs.gowithdme.com dari content/**/*.html -> situs statis di folder dist/.
Pakai:  python3 build.py        (lalu: python3 -m http.server 8000 -d dist)
Tulis halaman baru: buat content/<bagian>/<slug>.html, lalu daftarkan di NAV di bawah."""
import hashlib, html, json, re, shutil, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "dist"
SITE = "https://docs.gowithdme.com"
MAIN = "https://gowithdme.com/id/"
YEAR = date.today().year
OWNER = "Kalfin Agus Setiawan"
FIRST_YEAR = 2026
YEARS = str(FIRST_YEAR) if YEAR <= FIRST_YEAR else f"{FIRST_YEAR}–{YEAR}"
COPYRIGHT = f"© {YEARS} {OWNER} · GoWithDME. Seluruh hak dilindungi."
LICENSE_PATH = "/hak-cipta/lisensi-docs-dan-aset/"
LICENSE_URL = SITE + LICENSE_PATH
LICENSE_PATH_EN = "/en" + LICENSE_PATH
OG_IMAGE = SITE + "/assets/brand/og-image.png"
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
def tgl(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {BULAN[int(m) - 1]} {y}"
ASSET_V = hashlib.md5(b"".join((ROOT / "assets" / f).read_bytes() for f in ("docs.css", "docs.js"))).hexdigest()[:8]

# (bagian, judul, kunci ikon (lihat SVG), [(slug, judul, deskripsi singkat | None bila belum ditulis)])
NAV = [
 ("mulai", "Mulai", "rocket", [
   ("apa-itu-gowithdme", "Apa itu GoWithDME", "Kenali GoWithDME: portal info konser, festival, dan open trip gunung, plus cari teman jalan. Apa yang kami lakukan dan tidak lakukan."),
   ("peta-situs", "Peta situs dan subdomain", "Daftar alamat resmi GoWithDME (situs utama, blog, artis, Dea AI, pencarian, template, docs), cara mengenali alamat tiruan, dan rujukan untuk mesin."),
   ("daftar-dan-masuk", "Daftar dan masuk", "Cara membuat akun, masuk dengan email, Google, Facebook, Discord, GitHub, link email, atau Passkey, aturan nama dan password, serta pengaturan akun."),
   ("tampilan-dan-aplikasi", "Tampilan, mode hemat, dan aplikasi", "Tema terang/gelap, tampilan hemat untuk semua perangkat, memasang GoWithDME sebagai aplikasi, dan memakainya saat offline."),
   ("dea-ai", "Dea AI (asisten)", "Asisten AI GoWithDME: cara membuka dan memakai, pencarian web, lampiran, suara, slide, batas pemakaian, privasi, dan fitur yang segera hadir."),
   ("pertanyaan-umum", "Pertanyaan umum", "Jawaban singkat untuk pertanyaan yang sering muncul tentang akun, ajakan, pesan, privasi, dan tampilan, plus daftar istilah."),
 ]),
 ("event", "Event", "ticket", [
   ("menjelajah-event", "Menjelajah event", "Memahami daftar event: kategori, status (berlangsung, 7 hari ke depan, akan datang), tampilan kisi/daftar, dan event tersimpan."),
   ("filter-dan-lokasi", "Filter dan lokasi", "Menyaring event menurut kota, radius, waktu, harga, dan urutan. Termasuk alamat tautan filter yang bisa dibagikan."),
   ("jelajah-kota-dan-bulan", "Jelajah kota dan bulan", "Halaman event per kota dan per bulan: apa isinya, bentuk alamatnya, dan syarat sebuah kota atau bulan punya halaman sendiri."),
   ("pencarian", "Pencarian", "Satu kotak cari untuk event, kota, gunung, dan halaman. Pintasan keyboard dan awalan seperti event: dan kota:."),
   ("detail-event", "Membaca detail event", "Arti tiap bagian di kartu detail event: tanggal, harga, line-up, tombol tiket, kalender .ics, peta, dan bagikan."),
   ("artis", "Artis dan pengisi acara", "Direktori artis: cari nama, lihat jadwal tampil, status H-n, tombol tiket resmi, tambah ke kalender, peringkat Artis Paling Sering Manggung, dan footer. Cara memakai daftar artis dan halaman tiap artis."),
   ("profil-artis", "Melengkapi profil artis", "Mengusulkan perubahan profil, menambah foto, dan melaporkan data keliru di halaman artis: aturan isian, link resmi, anggota, dan proses persetujuan admin."),
   ("ajukan-event", "Mengajukan event", "Panduan mengisi formulir pengajuan event atau open trip, sampai disetujui admin."),
   ("blog-dan-artikel", "Blog dan artikel", "Membaca blog GoWithDME: panduan konser, tips gunung, dan kabar komunitas. Cara mencari, mengurutkan, memberi suka, membagikan, berkomentar, dan memakai arsip lama."),
 ]),
 ("gunung", "Gunung", "mountain", [
   ("open-trip-gunung", "Open trip gunung", "Mencari open trip pendakian, membaca info kuota, kesulitan, dan ketinggian, tips memilih penyelenggara, serta pintu ke enam alat bantu pendakian."),
   ("checklist-perlengkapan", "Checklist perlengkapan", "Daftar perlengkapan pendakian interaktif: centang yang sudah siap, progres tersimpan otomatis di perangkatmu."),
   ("kalkulator-patungan", "Kalkulator patungan", "Membagi biaya trip dengan adil: cadangan, jasa host, dan pembulatan, lengkap dengan contoh hitungan."),
   ("estimasi-waktu", "Estimasi waktu pendakian", "Memperkirakan waktu naik, turun, dan jam tiba dari jarak dan tanjakan (aturan Naismith), disesuaikan dengan kecepatan dan beban."),
   ("air-makanan-gas", "Air, makanan, dan gas", "Menghitung kebutuhan air, makanan, dan gas untuk kelompok per pendakian, lengkap dengan rumus patokannya."),
   ("suhu-puncak", "Suhu puncak dan angin", "Memperkirakan suhu di puncak dari suhu basecamp, efek angin (wind chill), dan peringatan mabuk ketinggian."),
   ("berat-ransel", "Cek berat ransel", "Membandingkan berat ransel dengan berat badan: batas aman untuk tektok dan bermalam, serta saran mengurangi beban."),
 ]),
 ("teman", "Cari Teman", "users", [
   ("ikut-ajakan", "Ikut ajakan barengan", "Menemukan ajakan teman jalan, meminta gabung, menunggu persetujuan host, dan memakai Ajakan saya."),
   ("buat-ajakan", "Membuat ajakan", "Menjadi host: membuat ajakan untuk event atau ajakan bebas, mengatur jangkauan, dan menerima atau menolak peserta."),
   ("aman-bertemu", "Aturan dan keamanan", "Aturan kontak WhatsApp, tips aman bertemu pertama kali, dan cara melapor."),
 ]),
 ("komunitas", "Komunitas dan Pesan", "message", [
   ("komunitas-kota", "Komunitas kota", "Papan kiriman per kota (cari teman, tanya info, tips), cara menulis dan membalas, serta grup chat kota."),
   ("pesan", "Pesan antar pengguna", "Mengirim teks, gambar, dan voice note (maks. 5 MB, kuota file 100 MB). Pesan tersimpan; hilang otomatis opsional. Kunci chat PIN atau sidik jari, permintaan pesan, blokir, dan lapor."),
 ]),
 ("profil", "Profil dan Privasi", "lock", [
   ("profil", "Profil", "Isi profil, cara mengedit, lencana, dasbor event mendatang dan favorit, serta melihat profil orang lain."),
   ("notifikasi-konser", "Notifikasi konser", "Ringkasan harian opsional tentang konser dan festival baru di kotamu: cara mengaktifkan, jangkauan, perangkat yang didukung, dan privasi."),
   ("privasi", "Privasi dan statistik tanpa cookie", "Tiga saklar privasi, daftar pengunjung terakhir, dan penghitung kunjungan anonim tanpa cookie."),
 ]),
 ("tiket", "Pindah Tiket", "swap", [
   ("surat-kuasa", "Surat kuasa pindah tiket", "Membuat surat kuasa atau pernyataan pengalihan tiket (PDF/Word) yang terisi data event dan identitas. Foto KTP dibaca di perangkatmu, tidak diunggah."),
 ]),
 ("penyelenggara", "Penyelenggara", "megaphone", [
   ("poster-dan-hak-cipta", "Poster dan hak cipta", "Aturan unggah poster, pernyataan izin publikasi, siapa pemilik konten, dan cara melapor bila karyamu dipakai tanpa izin."),
   ("iklan-dan-lencana", "Iklan dan lencana", "Paket Listing Komunitas, Sorotan Kota, dan Banner Nasional; cara memesan, tempat tayang, dan label Iklan/Sponsor/Partner/Promo."),
   ("template-blogger", "Template Blogger", "Template Blogger GWM Magazine (gratis) dan ringkasan GWM Drama (premium): cara masuk dan mengunduh, memasang, riwayat versi, Mode Atur, dan aturan pemakaiannya."),
   ("beli-template-premium", "Beli template premium", "Membeli GWM Drama: checkout, transfer bank atau QRIS, kode unik, unggah bukti, status pesanan, kunci lisensi, cara memasang, pindah blog, serta lisensi dan refund."),
 ]),
 ("hak-cipta", "Hak Cipta dan Lisensi", "shield", [
   ("kepemilikan", "Kepemilikan dan hak cipta", "Siapa pemilik apa di GoWithDME: yang dimiliki GoWithDME, yang dimiliki pihak lain, dan cara melapor bila karya disalin tanpa izin."),
   ("lisensi-docs-dan-aset", "Lisensi docs dan aset", "Yang boleh dan tidak boleh dilakukan dengan isi docs, tangkapan layar, dan aset GoWithDME, termasuk aturan kutipan, mesin AI, dan cara meminta izin."),
   ("nama-dan-logo", "Penggunaan nama dan logo", "Cara menulis nama GoWithDME, berkas logo resmi, warna, aturan pemakaian, dan cara mengenali tiruan."),
   ("aset-brand", "Aset brand dan icon pack", "Pratinjau dan unduhan logo, ikon aplikasi, gambar OG, dan icon pack GoWithDME dalam SVG, satu per satu atau satu paket zip."),
 ]),
]

# Di luar menu utama: tampil paling bawah di menu samping, dalam keadaan tertutup.
DEV = ("developer", "Untuk Developer", "terminal", [
 ("untuk-developer", "Untuk Developer", "Khusus yang ingin mencoba situs di komputer sendiri atau membantu memperbaikinya: cara menjalankan, mengubah, mengirim perubahan, dan pembaruan otomatis. Pengguna biasa tidak perlu membaca ini."),
 ("api-event", "API Event (publik)", "API baca-saja untuk daftar event GoWithDME: tanpa kunci, dengan CORS, wajib mencantumkan sumber."),
 ("api-kunci", "API dengan kunci", "Daftarkan aplikasi, buat kunci, lalu baca data event dan gunung: endpoint, batas pemakaian, dan kode kesalahan."),
])

# ---------- Versi Inggris (/en/) ----------
# Semua halaman ID punya versi EN. Isi di content-en/<bagian>/<slug>.html. Halaman ID yang belum diterjemahkan tetap bisa ditautkan dari EN (build tidak menandainya rusak).
BULAN_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
EN_NAV = [
 ("mulai", "Start here", "rocket", [
   ("apa-itu-gowithdme", "What is GoWithDME", "What GoWithDME is: an info portal for concerts, festivals, and open-trip mountain hikes in Indonesia, plus a way to find travel buddies. What we do and what we do not do."),
   ("peta-situs", "Site map and subdomains", "A list of official GoWithDME addresses (main site, blog, artists, Dea AI, search, templates, docs), how to spot imitation addresses, and pointers for machines."),
   ("daftar-dan-masuk", "Sign up and log in", "How to create an account, log in with email, Google, Facebook, Discord, GitHub, an email link, or a Passkey, name and password rules, and account settings."),
   ("tampilan-dan-aplikasi", "Display, saver mode, and app", "Light/dark theme, the saver display for every device, installing GoWithDME as an app, and using it offline."),
   ("dea-ai", "Dea AI (assistant)", "GoWithDME's AI assistant: how to open and use it, web search, attachments, voice, slides, usage limits, privacy, and features coming soon."),
   ("pertanyaan-umum", "FAQ and glossary", "Short answers to common questions about accounts, invites, messages, privacy, display, notifications, and copyright, plus a glossary."),
 ]),
 ("event", "Events", "ticket", [
   ("menjelajah-event", "Browsing events", "Understand the event list: categories, status (happening now, next 7 days, upcoming), grid or list view, and saved events."),
   ("filter-dan-lokasi", "Filters and location", "Narrow events by city, radius, time, price, and order, including filter link addresses you can share."),
   ("jelajah-kota-dan-bulan", "Explore by city and month", "Event pages per city and per month: what they contain, their address format, and the minimum for a city or month to get its own page."),
   ("pencarian", "Search", "One search box for events, cities, mountains, and pages. Keyboard shortcuts and prefixes such as event: and kota:."),
   ("detail-event", "Reading event details", "What each part of an event detail card means: date, price, line-up, ticket buttons, .ics calendar file, map, and share."),
   ("artis", "Artists and performers", "The artist directory: search names, see schedules, D-n status, official ticket buttons, add to calendar, the Most Frequent Performers ranking, and the footer. How to use the artist list and each artist's page."),
   ("profil-artis", "Completing an artist profile", "Suggest profile changes, add photos, and report wrong data on artist pages: field rules, official links, members, and the admin approval process."),
   ("ajukan-event", "Submitting an event", "A guide to filling in the event or open-trip submission form, up to admin approval."),
   ("blog-dan-artikel", "Blog and articles", "Reading the GoWithDME blog: concert guides, hiking tips, and community news. How to search, sort, like, share, comment, and use the old archive."),
 ]),
 ("gunung", "Hiking", "mountain", [
   ("open-trip-gunung", "Mountain open trips", "Find open-trip hikes, read quota, difficulty, and altitude, choose an organizer safely, and reach the six hiking tools."),
   ("checklist-perlengkapan", "Packing checklist", "An interactive hiking gear list: tick what is ready, with progress saved on your device."),
   ("kalkulator-patungan", "Cost splitter", "Split trip costs fairly with a buffer, host fee, and rounding, with worked examples."),
   ("estimasi-waktu", "Hike time estimator", "Estimate time up, down, and arrival from distance and climb using Naismith's rule."),
   ("air-makanan-gas", "Water, food, and gas", "Work out what a hiking group needs, with the rules behind the numbers."),
   ("suhu-puncak", "Summit temperature and wind", "Estimate summit temperature, wind chill, and altitude sickness risk."),
   ("berat-ransel", "Pack weight check", "Compare pack weight with body weight for day hikes and overnight trips."),
 ]),
 ("teman", "Find Buddies", "users", [
   ("ikut-ajakan", "Joining a meet-up invite", "Find invites to go to events together, ask to join, wait for the host's approval, and use My invites."),
   ("buat-ajakan", "Creating an invite", "Become a host: create an invite for an event or an open invite, set its reach, and accept or decline participants."),
   ("aman-bertemu", "Rules and safety", "WhatsApp contact rules, tips for meeting someone for the first time, and how to report a problem."),
 ]),
 ("komunitas", "Community and Messages", "message", [
   ("komunitas-kota", "City communities", "Post boards per city (find buddies, ask for info, tips), how to write and reply, and city group chats."),
   ("pesan", "Messages between users", "Send text, images, and voice notes (max 5 MB, 100 MB file quota). Messages are kept; disappearing messages are optional. Chat lock with PIN or fingerprint, message requests, blocking, and reporting."),
 ]),
 ("profil", "Profile and Privacy", "lock", [
   ("profil", "Profile", "Fill in your profile, how to edit it, badges, the dashboard of upcoming and favorite events, and viewing other people's profiles."),
   ("notifikasi-konser", "Concert notifications", "An optional daily digest of new concerts and festivals in your city: how to turn it on, the range, supported devices, and privacy."),
   ("privasi", "Privacy and cookie-free statistics", "The three privacy switches, the recent visitor list, and the anonymous cookie-free visit counter."),
 ]),
 ("tiket", "Ticket Transfer", "swap", [
   ("surat-kuasa", "Ticket transfer letter", "Create an authorization letter or transfer statement (PDF/Word) pre-filled with event and ID details. ID photos are read on your device, not uploaded."),
 ]),
 ("penyelenggara", "Organizers", "megaphone", [
   ("poster-dan-hak-cipta", "Posters and copyright", "Poster upload rules, the publication permission statement, who owns the content, and how to report it if your work is used without permission."),
   ("iklan-dan-lencana", "Ads and labels", "Community Listing, City Spotlight, and National Banner packages; how to order, where they appear, and the Ad/Sponsored/Partner/Promo labels."),
   ("template-blogger", "Blogger templates", "The free GWM Magazine Blogger template and a summary of GWM Drama (premium): how to log in and download, install, version history, Set-up Mode, and terms of use."),
   ("beli-template-premium", "Buying a premium template", "Buying GWM Drama: checkout, bank transfer or QRIS, unique code, uploading proof, order status, license key, installing, moving blogs, plus license and refunds."),
 ]),
 ("hak-cipta", "Copyright and License", "shield", [
   ("kepemilikan", "Ownership and copyright", "Who owns what at GoWithDME: what GoWithDME owns, what others own, and how to report a work that is copied without permission."),
   ("lisensi-docs-dan-aset", "Docs and assets license", "What you may and may not do with the docs content, screenshots, and GoWithDME assets, including quoting rules, AI engines, and how to ask for permission."),
   ("nama-dan-logo", "Using the name and logo", "How to write the GoWithDME name, the official logo files, colors, usage rules, and how to spot imitations."),
   ("aset-brand", "Brand assets and icon pack", "Preview and download the GoWithDME logos, app icons, OG images, and icon pack in SVG, one by one or as a single zip package."),
 ]),
]
DEV_EN = ("developer", "For Developers", "terminal", [
 ("untuk-developer", "For Developers", "For anyone who wants to run the site locally or help improve it: how to run it, edit it, send changes, and how automatic updates work."),
 ("api-event", "Event API (public)", "A read-only API for the GoWithDME event list: no key, CORS enabled, attribution required."),
 ("api-kunci", "API with a key", "Register an app, create a key, and read event and mountain data: endpoints, usage limits, and errors."),
])
EN_PAIRS = {(sec, slug) for sec, _, _, pages in EN_NAV + [DEV_EN] for slug, _, _ in pages}
UI = {
 "id": dict(lang="id", prefix="", base="/", locale="id_ID", skip="Lompat ke isi", menu="Buka menu panduan", search_aria="Cari di panduan", dlg="Cari panduan",
            search_btn="Cari panduan…", site="Ke situs", theme="Ganti tema terang atau gelap", nav_aria="Daftar panduan",
            ph="Cari: patungan, lupa password, kalender…", sw="EN", swt="Read this page in English"),
 "en": dict(lang="en", prefix="/en", base="/en/", locale="en_US", skip="Skip to content", menu="Open the guide menu", search_aria="Search the guides", dlg="Search the guides",
            search_btn="Search guides…", site="Go to site", theme="Switch light or dark theme", nav_aria="Guide list",
            ph="Search: invite, forgot password, safety…", sw="ID", swt="Baca halaman ini dalam bahasa Indonesia"),
}
T = UI["id"]
def set_lang(l):
    global T
    T = UI[l]
MAIN_EN = "https://gowithdme.com/en/"
COPYRIGHT_EN = f"© {YEARS} {OWNER} · GoWithDME. All rights reserved."
FOOT_LINKS_EN = [
 ("About", "https://gowithdme.com/en/about"), ("Help", "https://gowithdme.com/en/bantuan"),
 ("Blog", "https://blog.gowithdme.com"), ("Docs", "https://docs.gowithdme.com/en/"), ("Search", "/en/search.html"),
 ("Artists", "https://artis.gowithdme.com/en/"), ("Templates", "https://gowithdme.com/en/template"),
 ("Docs license", LICENSE_PATH_EN), ("Terms", "https://gowithdme.com/en/terms"), ("Privacy", "https://gowithdme.com/en/privacy"),
 ("Copyright", "https://gowithdme.com/en/copyright"), ("Contact", "https://gowithdme.com/en/bantuan#kontak"),
 ("Sitemap", "/sitemap.xml"),
]
def tgl_en(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {BULAN_EN[int(m) - 1]} {y}"

# Ikon garis gaya Lucide: viewBox 24, garis 1.75, ujung bulat. Satu gaya untuk semua.
SVG = {
 "rocket": '<path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/>',
 "ticket": '<path d="M2 9a3 3 0 0 1 0 6v2a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-2a3 3 0 0 1 0-6V7a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M13 5v2"/><path d="M13 17v2"/><path d="M13 11v2"/>',
 "mountain": '<path d="m8 3 4 8 5-5 5 15H2L8 3z"/>',
 "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
 "message": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
 "lock": '<rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
 "swap": '<path d="M8 3 4 7l4 4"/><path d="M4 7h16"/><path d="m16 21 4-4-4-4"/><path d="M20 17H4"/>',
 "megaphone": '<path d="m3 11 18-5v12L3 14v-3z"/><path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/>',
 "terminal": '<polyline points="4 17 10 11 4 5"/><line x1="12" x2="20" y1="19" y2="19"/>',
 "bulb": '<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
 "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
 "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
 "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
 "menu": '<line x1="4" x2="20" y1="12" y2="12"/><line x1="4" x2="20" y1="6" y2="6"/><line x1="4" x2="20" y1="18" y2="18"/>',
 "moon": '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
 "ig": '<rect width="20" height="20" x="2" y="2" rx="5" ry="5"/><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/><line x1="17.5" x2="17.51" y1="6.5" y2="6.5"/>',
 "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
 "arrow": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
}
def svg(name, size=24):
    return f'<svg class="i" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{SVG[name]}</svg>'

FAVICON = "data:image/svg+xml,%3Csvg%20xmlns='http://www.w3.org/2000/svg'%20viewBox='0%200%2064%2064'%20role='img'%20aria-label='GoWithDME'%3E%3Crect%20width='64'%20height='64'%20rx='14'%20fill='%230E5A46'/%3E%3Cpath%20d='M46.7%2023.5A17%2017%200%201%200%2049%2032'%20fill='none'%20stroke='%23fff'%20stroke-width='8'%20stroke-linecap='round'/%3E%3Cpath%20d='M33%2032H49'%20fill='none'%20stroke='%23E4501A'%20stroke-width='8'%20stroke-linecap='round'/%3E%3C/svg%3E"

# Logo persis dari situs utama (src/_bar.html): kotak hijau, G putih, garis oranye; teks GoWith + DME oranye.
LOGO_MARK = '<svg class="mark" viewBox="0 0 32 32" aria-hidden="true" focusable="false"><rect class="mk-bg" width="32" height="32" rx="7.5"/><path class="mk-g" d="M23.35 11.75A8.5 8.5 0 1 0 24.5 16"/><path class="mk-b" d="M16.5 16H24.5"/></svg>'
LOGO_WORD = '<span class="w">GoWith<b>DME</b></span>'

# ---------- pembantu ----------
def slugify(s):
    s = re.sub(r"<[^>]+>", "", s).lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "bagian"

CO = {"tip": svg("bulb", 20), "note": svg("info", 20), "warn": svg("alert", 20)}
def shortcodes(t):
    def rep(m):
        kind, title, body = m.group(1), (m.group(2) or "").strip(), m.group(3).strip()
        head = f"<strong>{title}</strong>" if title else ""
        if not body.startswith("<p"):
            body = f"<p>{body}</p>"
        return f'<div class="co {kind}"><b aria-hidden="true">{CO[kind]}</b><div>{head}{body}</div></div>'
    return re.sub(r"\[\[(tip|note|warn)([^\]]*)\]\](.*?)\[\[/\1\]\]", rep, t, flags=re.S)

def wrap_tables(t):
    return re.sub(r"(<table>.*?</table>)", r'<div class="tw">\1</div>', t, flags=re.S)

def add_ids(t):
    heads, seen = [], set()
    def rep(m):
        lvl, inner = m.group(1), m.group(2)
        base = slugify(inner); sid = base; n = 2
        while sid in seen:
            sid = f"{base}-{n}"; n += 1
        seen.add(sid)
        if lvl == "2":
            heads.append((sid, re.sub(r"<[^>]+>", "", inner)))
        return f'<h{lvl} id="{sid}">{inner}<a class="a" href="#{sid}" aria-label="Tautan ke bagian ini">#</a></h{lvl}>'
    return re.sub(r"<h([23])>(.*?)</h\1>", rep, t, flags=re.S), heads

def text_of(t):
    t = re.sub(r'<a class="a"[^>]*>.*?</a>', "", t, flags=re.S)
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()

def url(sec, slug): return f"{T['prefix']}/{sec}/{slug}/"

def nav_html(cur):
    out = ['<a href="/"' + (' aria-current="page"' if cur == "/" else "") + '>Beranda docs</a>']
    for sec, title, ico, pages in NAV:
        out.append(f"<h4>{title}</h4>")
        for slug, t, d in pages:
            if d:
                u = url(sec, slug)
                out.append(f'<a href="{u}"' + (' aria-current="page"' if u == cur else "") + f">{t}</a>")
            else:
                out.append(f'<span class="soon">{t}<small>segera</small></span>')
    sec, title, ico, pages = DEV
    opened = " open" if any(url(sec, sl) == cur for sl, _, _ in pages) else ""
    links = "".join(f'<a href="{url(sec, sl)}"' + (' aria-current="page"' if url(sec, sl) == cur else "") + f">{t}</a>" for sl, t, d in pages)
    out.append(f'<details class="dev"{opened}><summary>{title}</summary>{links}</details>')
    return "\n".join(out)

# Footer mini v8 (meniru situs utama; docs beda domain, jadi alamat lengkap).
FOOT_LINKS = [
 ("Tentang", "https://gowithdme.com/id/about"), ("Bantuan", "https://gowithdme.com/id/bantuan"),
 ("Blog", "https://blog.gowithdme.com"), ("Docs", "https://docs.gowithdme.com"), ("Search", "/search.html"),
 ("Artis", "https://artis.gowithdme.com/id/"), ("Template", "https://gowithdme.com/id/template"),
 ("Lisensi docs", LICENSE_PATH), ("Syarat", "https://gowithdme.com/id/terms"), ("Privasi", "https://gowithdme.com/id/privacy"),
 ("Hak Cipta", "https://gowithdme.com/id/copyright"), ("Kontak", "https://gowithdme.com/id/bantuan#kontak"),
 ("Sitemap", "/sitemap.xml"),
]
# Sudah ada di header/menu atau di baris bawah footer.
FOOT_SKIP = {"Docs", "Search", "Artis", "Artists", "Template", "Templates", "Lisensi docs", "Docs license", "Kontak", "Contact"}
def foot_html():
    links = "".join(f'<a href="{u}">{t}</a>' for t, u in FOOT_LINKS if t not in FOOT_SKIP)
    ig = f'<a class="ft-ig" href="https://www.instagram.com/gowithdme" target="_blank" rel="noopener" aria-label="Instagram GoWithDME">{svg("ig", 18)}</a>'
    return f'<footer class="ft"><a class="logo ft-brand" href="https://gowithdme.com" aria-label="GoWithDME">{LOGO_MARK}{LOGO_WORD}</a><nav class="ft-n" aria-label="Tautan situs">{links}{ig}</nav><p class="ft-by">© {YEARS} {OWNER} · GoWithDME · Produk <a href="https://dme.my.id" target="_blank" rel="noopener">DME Studio</a></p><p class="lic">Seluruh hak dilindungi. Poster dan merek event milik pemegang hak masing-masing. <a href="{LICENSE_PATH}">Lisensi docs</a>.</p></footer>'

def nav_html_en(cur):
    out = ['<a href="/en/"' + (' aria-current="page"' if cur == "/en/" else "") + '>Docs home</a>']
    for sec, title, ico, pages in EN_NAV:
        out.append(f"<h4>{title}</h4>")
        for slug, t, d in pages:
            u = url(sec, slug)
            out.append(f'<a href="{u}"' + (' aria-current="page"' if u == cur else "") + f">{t}</a>")
    sec, title, ico, pages = DEV_EN
    opened = " open" if any(url(sec, sl) == cur for sl, _, _ in pages) else ""
    links = "".join(f'<a href="{url(sec, sl)}"' + (' aria-current="page"' if url(sec, sl) == cur else "") + f">{t}</a>" for sl, t, d in pages)
    out.append(f'<details class="dev"{opened}><summary>{title}</summary>{links}</details>')
    out.append('<h4>More guides</h4><a href="/" lang="id">All guides (Indonesian)</a>')
    return "\n".join(out)

def foot_html_en():
    links = "".join(f'<a href="{u}">{t}</a>' for t, u in FOOT_LINKS_EN if t not in FOOT_SKIP)
    ig = f'<a class="ft-ig" href="https://www.instagram.com/gowithdme" target="_blank" rel="noopener" aria-label="GoWithDME on Instagram">{svg("ig", 18)}</a>'
    return f'<footer class="ft"><a class="logo ft-brand" href="https://gowithdme.com" aria-label="GoWithDME">{LOGO_MARK}{LOGO_WORD}</a><nav class="ft-n" aria-label="Site links">{links}{ig}</nav><p class="ft-by">© {YEARS} {OWNER} · GoWithDME · A product by <a href="https://dme.my.id" target="_blank" rel="noopener">DME Studio</a></p><p class="lic">All rights reserved. Posters and event brands belong to their respective rights holders. <a href="{LICENSE_PATH_EN}">Docs license</a>.</p></footer>'

def jsonld(title, desc, path, crumbs=None, modified=None, kind="WebPage"):
    owner = {"@type": "Person", "name": OWNER}
    org = {"@type": "Organization", "@id": "https://gowithdme.com/#org", "name": "GoWithDME", "url": "https://gowithdme.com/",
           "logo": SITE + "/assets/brand/icon-512.png", "founder": owner, "sameAs": ["https://www.instagram.com/gowithdme"]}
    page = {"@type": kind, "name": title, "headline": title[:110], "description": desc, "url": SITE + path, "inLanguage": T["lang"],
            "image": OG_IMAGE, "isPartOf": {"@type": "WebSite", "name": "Docs GoWithDME", "url": SITE + "/"},
            "publisher": {"@id": org["@id"]}, "author": owner, "copyrightHolder": owner, "copyrightYear": FIRST_YEAR,
            "copyrightNotice": COPYRIGHT_EN if T["lang"] == "en" else COPYRIGHT, "license": LICENSE_URL}
    if modified: page["dateModified"] = modified
    graph = [org, page]
    if crumbs:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p} for i, (n, p) in enumerate(crumbs)]})
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/ld+json">{data}</script>'

def layout(title, desc, path, body, toc="", crumb="", extra_head="", ld=None, alt=None):
    canon = SITE + path
    full_title = title if path in ("/", "/en/") else f"{title} — Docs GoWithDME"
    en = T["lang"] == "en"
    cp = COPYRIGHT_EN if en else COPYRIGHT
    alts, sw = "", ""
    if alt:  # alt = {"id": path ID, "en": path EN}: hreflang dua arah + tombol bahasa
        alts = (f'<link rel="alternate" hreflang="id" href="{SITE}{alt["id"]}"><link rel="alternate" hreflang="en" href="{SITE}{alt["en"]}">'
                f'<link rel="alternate" hreflang="x-default" href="{SITE}{alt["id"]}">')
        sw = f'<a class="top-link tl-s" href="{alt["id" if en else "en"]}" hreflang="{"id" if en else "en"}" lang="{"id" if en else "en"}" title="{T["swt"]}">{T["sw"]}</a>'
    head_extra = (f'<meta name="author" content="{OWNER}"><meta name="copyright" content="{html.escape(cp)}">{alts}'
                  f'<link rel="license" href="{LICENSE_URL}">'
                  f'<meta name="tdm-reservation" content="1"><meta name="tdm-policy" content="{LICENSE_URL}">'
                  f'<meta property="og:locale" content="{T["locale"]}"><meta property="og:image" content="{OG_IMAGE}">'
                  f'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
                  f'<meta name="twitter:card" content="summary_large_image">'
                  + (jsonld(title, desc, path, **ld) if ld is not None else ""))
    return f"""<!DOCTYPE html>
<html lang="{T["lang"]}" data-base="{T["base"]}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<script>(function(){{var t=null;try{{t=localStorage.getItem("gwm-theme")}}catch(e){{}}if(t!=="dark"&&t!=="light")t=matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light";document.documentElement.setAttribute("data-theme",t)}})()</script>
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}"><link rel="icon" href="{FAVICON}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Docs GoWithDME"><meta property="og:title" content="{html.escape(full_title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{canon}">
<meta name="theme-color" content="#0E5A46">{head_extra}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="/assets/docs.css?v={ASSET_V}">{extra_head}
</head><body>
<a class="skip" href="#isi">{T["skip"]}</a>
<header class="bar">
  <button class="ib menu-btn" id="menuBtn" type="button" aria-label="{T['menu']}" aria-expanded="false">{svg("menu", 20)}</button>
  <a class="logo" href="{T["base"]}" aria-label="GoWithDME Docs">{LOGO_MARK}{LOGO_WORD}<em>Docs</em></a>
  <span class="sp"></span>
  <button class="sbtn" type="button" data-search aria-label="{T['search_aria']}">{svg("search", 18)}<span>{T['search_btn']}</span><kbd>Ctrl K</kbd></button>
  <a class="top-link tl-s" href="{T["prefix"]}/search.html">Search</a>
  {sw}<a class="top-link" href="{MAIN_EN if en else MAIN}">{T["site"]}</a>
  <button class="ib" id="themeBtn" type="button" aria-label="{T['theme']}">{svg("moon", 20)}</button>
</header>
<div class="wrap">
<nav class="nav" aria-label="{T['nav_aria']}">
{nav_html_en(path) if en else nav_html(path)}
</nav>
<main id="isi">
{body}
</main>
<aside class="toc" aria-label="Di halaman ini">{toc}</aside>
</div>
{foot_html_en() if en else foot_html()}
<dialog class="sd" id="sd" aria-label="{T['dlg']}"><div class="sp-box"><div class="sp-in">{svg("search", 20)}<input id="sq" type="search" placeholder="{T['ph']}" autocomplete="off" aria-label="{'Keyword' if en else 'Kata kunci'}"><kbd>Esc</kbd></div><div class="sp-res" id="sres"></div></div></dialog>
<script src="/assets/docs.js?v={ASSET_V}" defer></script>
</body></html>
"""

def build_en(urls, lastmod):
    """Bangun /en/ dari content-en/. Mengembalikan (indeks pencarian, baris llms.txt, masalah)."""
    set_lang("en")
    problems, index, ll = [], [], ["## English", ""]
    (OUT / "en" / "assets").mkdir(parents=True, exist_ok=True)
    flat = [(sec, st, slug, t, d) for sec, st, ico, pages in EN_NAV for slug, t, d in pages]
    n_main = len(flat)
    flat += [(DEV_EN[0], DEV_EN[1], slug, t, d) for slug, t, d in DEV_EN[3]]
    ok_targets = {url(s, sl) for s, _, sl, _, _ in flat} | {"/en/", "/en/search.html"}
    for i, (sec, st, slug, title, desc) in enumerate(flat):
        src = ROOT / "content-en" / sec / f"{slug}.html"
        if not src.exists():
            problems.append(f"EN: isi belum ada: {src}"); continue
        txt = src.read_text(encoding="utf-8")
        mu = re.match(r"\s*<!--updated:(\d{4}-\d{2}-\d{2})-->\s*", txt)
        upd = mu.group(1) if mu else None
        if mu: txt = txt[mu.end():]
        raw = wrap_tables(shortcodes(txt))
        raw, heads = add_ids(raw)
        raw = raw.replace('aria-label="Tautan ke bagian ini"', 'aria-label="Link to this section"')
        u = url(sec, slug)
        toc = ("<b>On this page</b>" + "".join(f'<a href="#{s}">{html.escape(h)}</a>' for s, h in heads)) if heads else ""
        is_dev = sec == DEV_EN[0]
        prev = flat[i - 1] if i and not is_dev else None
        nxt = flat[i + 1] if i + 1 < n_main and not is_dev else None
        pn = '<div class="pn">'
        pn += (f'<a href="{url(prev[0], prev[2])}"><small>← Previous</small><b>{prev[3]}</b></a>' if prev else "<span></span>")
        pn += (f'<a class="n" href="{url(nxt[0], nxt[2])}"><small>Next →</small><b>{nxt[3]}</b></a>' if nxt else "")
        pn += "</div>"
        fb = f'<div class="fb"><p>Something unclear or out of date? Write to <a href="mailto:halo@gowithdme.com?subject=Docs%20feedback%3A%20{html.escape(title)}">halo@gowithdme.com</a> and we will fix it.</p></div>'
        body = (f'<article><p class="crumb"><a href="/en/">Docs</a> › {st}</p><h1>{title}</h1><p class="lead">{html.escape(desc)}</p>'
                + (f'<p class="upd">Updated {tgl_en(upd)}</p>' if upd else "") + f"{raw}{fb}{pn}</article>")
        out = OUT / "en" / sec / slug / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        crumbs = [("Docs", "/en/"), (st, url(sec, next(sl for sl, _, _ in dict((s, p) for s, _, _, p in EN_NAV + [DEV_EN])[sec]))), (title, u)]
        out.write_text(layout(title, desc, u, body, toc, ld={"crumbs": crumbs, "modified": upd, "kind": "TechArticle"}, alt={"id": u[3:], "en": u}), encoding="utf-8")
        urls.append(u); lastmod[u] = upd
        index.append({"u": u, "t": title, "s": st, "d": desc, "h": [h for _, h in heads], "b": text_of(raw)[:6000]})
        ll.append(f"- [{title}]({SITE}{u}): {desc}")
        for m in re.finditer(r'href="(/[^"#]*)', raw):
            tgt = m.group(1)
            if tgt.startswith("/assets") or tgt in ok_targets or tgt in ("/llms.txt", "/license.txt", "/sitemap.xml"): continue
            if any(tgt == f"/{s}/{sl}/" for s, _, _, pages in NAV + [DEV] for sl, _, _ in pages): continue  # halaman ID (belum ada versi EN)
            problems.append(f"{u}: tautan rusak {tgt}")
    # beranda EN
    cards = ""
    for sec, st, ico, pages in EN_NAV:
        names = " · ".join(html.escape(p[1]) for p in pages[:3])
        cards += (f'<a class="card" href="{url(sec, pages[0][0])}"><span class="ic">{svg(ico)}</span><span class="tx"><b>{st}</b><span class="d">{names}</span></span>'
                  f'<span class="m">{len(pages)} pages {svg("arrow", 16)}</span></a>')
    home = f"""<div class="hero"><h1>The <em>GoWith<b>DME</b></em> guide</h1>
<p class="lead">Finding concerts and open trips, meeting travel buddies, and staying safe doing it, explained step by step. Every guide is available in English and in Indonesian.</p>
<div class="row"><a class="btn" href="/en/mulai/apa-itu-gowithdme/">Start here</a><button class="btn line" type="button" data-search>{svg("search", 18)}Search guides</button></div></div>
<h2 id="topics" style="margin-top:44px">Pick a topic</h2>
<div class="cards">{cards}</div>
<div class="co note"><b aria-hidden="true">{CO["note"]}</b><div><strong>Need a quick answer?</strong><p>Try <a href="{MAIN_EN}bantuan">Help &amp; FAQ</a> on the main site or write to <a href="mailto:halo@gowithdme.com">halo@gowithdme.com</a>. The guides are also available in <a href="/" lang="id">Indonesian</a>.</p></div></div>"""
    (OUT / "en" / "index.html").write_text(layout("GoWithDME guide", "Official GoWithDME guides in English: how to sign up, browse events and artists, join or create meet-up invites, and stay safe meeting people for the first time.", "/en/", home, ld={"kind": "WebPage"}, alt={"id": "/", "en": "/en/"}), encoding="utf-8")
    urls.append("/en/")
    ex = "".join(f'<button type="button" class="chip" data-q="{q}">{q}</button>' for q in ("invite", "forgot password", "safety", "WhatsApp"))
    sp = (f'<article class="spage"><h1>Search guides</h1><p class="lead">Type a keyword and results appear instantly. This only searches the English guides.</p>'
          f'<form class="sf" role="search" action="/en/search.html" method="get" onsubmit="return false"><label class="sr" for="spq">Keyword</label>{svg("search", 20)}'
          f'<input id="spq" name="q" type="search" placeholder="{T["ph"]}" autocomplete="off" spellcheck="false" enterkeyhint="search" maxlength="100"></form>'
          f'<div class="sx" id="spex">Try: {ex}</div><p class="sps" id="spst" role="status" aria-live="polite"></p><ol class="sl" id="spl"></ol>'
          f'<noscript><p class="sps">Search needs JavaScript. Use the guide menu on the side to browse.</p></noscript></article>')
    (OUT / "en" / "search.html").write_text(layout("Search guides", "Search all English GoWithDME guides.", "/en/search.html", sp), encoding="utf-8")
    (OUT / "en" / "assets" / "search-index.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    set_lang("id")
    return ll + [""], problems

def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    for f in (ROOT / "assets").iterdir():
        if f.is_dir():
            shutil.copytree(f, OUT / "assets" / f.name)
        else:
            shutil.copy(f, OUT / "assets" / f.name)
    secfirst = {sec: next(sl for sl, _, d in pages if d) for sec, _, _, pages in NAV + [DEV]}
    secname = {sec: st for sec, st, _, _ in NAV + [DEV]}
    lastmod = {}

    flat_main = [(sec, st, ico, slug, t, d) for sec, st, ico, pages in NAV for slug, t, d in pages if d]
    flat = flat_main + [(DEV[0], DEV[1], DEV[2], slug, t, d) for slug, t, d in DEV[3] if d]
    index, urls = [], ["/"]
    problems = []

    for i, (sec, st, ico, slug, title, desc) in enumerate(flat):
        src = ROOT / "content" / sec / f"{slug}.html"
        if not src.exists():
            problems.append(f"isi belum ada: {src}"); continue
        txt = src.read_text(encoding="utf-8")
        mu = re.match(r"\s*<!--updated:(\d{4}-\d{2}-\d{2})-->\s*", txt)
        upd = mu.group(1) if mu else None
        if mu: txt = txt[mu.end():]
        raw = wrap_tables(shortcodes(txt))
        raw, heads = add_ids(raw)
        u = url(sec, slug)
        toc = ("<b>Di halaman ini</b>" + "".join(f'<a href="#{s}">{html.escape(h)}</a>' for s, h in heads)) if heads else ""
        is_dev = sec == DEV[0]
        prev = flat[i - 1] if i and not is_dev else None
        nxt = flat[i + 1] if i + 1 < len(flat_main) and not is_dev else None
        pn = '<div class="pn">'
        pn += (f'<a href="{url(prev[0], prev[3])}"><small>← Sebelumnya</small><b>{prev[4]}</b></a>' if prev else "<span></span>")
        pn += (f'<a class="n" href="{url(nxt[0], nxt[3])}"><small>Berikutnya →</small><b>{nxt[4]}</b></a>' if nxt else "")
        pn += "</div>"
        fb = f'<div class="fb"><p>Ada yang kurang jelas atau sudah tidak sesuai? Tulis ke <a href="mailto:halo@gowithdme.com?subject=Masukan%20docs%3A%20{html.escape(title)}">halo@gowithdme.com</a>, kami perbaiki.</p></div>'
        body = (f'<article><p class="crumb"><a href="/">Docs</a> › {st}</p><h1>{title}</h1><p class="lead">{html.escape(desc)}</p>'
                + (f'<p class="upd">Diperbarui {tgl(upd)}</p>' if upd else "")
                + f"{raw}{fb}{pn}</article>")
        out = OUT / sec / slug / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        crumbs = [("Docs", "/"), (st, url(sec, secfirst[sec])), (title, u)]
        alt = {"id": u, "en": "/en" + u} if (sec, slug) in EN_PAIRS else None
        out.write_text(layout(title, desc, u, body, toc, ld={"crumbs": crumbs, "modified": upd, "kind": "TechArticle"}, alt=alt), encoding="utf-8")
        urls.append(u); lastmod[u] = upd
        index.append({"u": u, "t": title, "s": st, "d": desc, "h": [h for _, h in heads], "b": text_of(raw)[:6000]})
        # cek tautan internal
        for m in re.finditer(r'href="(/[^"#]*)', raw):
            tgt = m.group(1)
            if tgt.startswith("/assets") or tgt in ("/llms.txt", "/license.txt", "/sitemap.xml"): continue
            ok = any(tgt == url(s, sl) for s, _, _, sl, _, _ in flat) or tgt == "/"
            if not ok: problems.append(f"{u}: tautan rusak/belum ada {tgt}")

    # beranda
    cards = ""
    for sec, st, ico, pages in NAV:
        done = [p for p in pages if p[2]]
        if not done: continue
        first = done[0]
        names = " · ".join(html.escape(p[1]) for p in done[:3])
        more = f" · +{len(done) - 3} lainnya" if len(done) > 3 else ""
        cards += (f'<a class="card" href="{url(sec, first[0])}"><span class="ic">{svg(ico)}</span>'
                  f'<span class="tx"><b>{st}</b><span class="d">{names}{more}</span></span>'
                  f'<span class="m">{len(done)} halaman {svg("arrow", 16)}</span></a>')
    soon = [f"{st}" for sec, st, ico, pages in NAV if not any(p[2] for p in pages)]
    if soon:
        help_note = f'''<div class="co note"><b aria-hidden="true">{CO["note"]}</b><div><strong>Docs ini dibangun bertahap</strong><p>Bagian yang belum selesai ({", ".join(soon)}) sudah tampil di menu samping dengan label “segera”. Butuh jawaban cepat? Lihat <a href="{MAIN}bantuan">Bantuan &amp; FAQ</a> atau tulis ke <a href="mailto:halo@gowithdme.com">halo@gowithdme.com</a>.</p></div></div>'''
    else:
        help_note = f'''<div class="co note"><b aria-hidden="true">{CO["note"]}</b><div><strong>Butuh jawaban cepat?</strong><p>Lihat <a href="/mulai/pertanyaan-umum/">Pertanyaan umum</a>, <a href="{MAIN}bantuan">Bantuan &amp; FAQ</a> di situs utama, atau tulis ke <a href="mailto:halo@gowithdme.com">halo@gowithdme.com</a>.</p></div></div>'''
    home = f"""<div class="hero"><h1>Panduan lengkap <em>GoWith<b>DME</b></em></h1>
<p class="lead">Dari mencari konser dan open trip, mengajak teman jalan, sampai mengajukan event sendiri. Semua dijelaskan langkah demi langkah, dengan bahasa yang gampang.</p>
<div class="row"><a class="btn" href="/mulai/apa-itu-gowithdme/">Mulai dari sini</a><button class="btn line" type="button" data-search>{svg("search", 18)}Cari panduan</button></div></div>
<h2 id="topik" style="margin-top:44px">Pilih topik</h2>
<div class="cards">{cards}</div>
{help_note}"""
    (OUT / "index.html").write_text(layout("Panduan GoWithDME", "Panduan resmi GoWithDME: cara memakai portal info konser, festival, dan open trip gunung, mencari teman jalan, dan mengajukan event.", "/", home, ld={"kind": "WebPage"}, alt={"id": "/", "en": "/en/"}), encoding="utf-8")

    # halaman Search (halaman alat: tidak masuk NAV, tidak dihitung sebagai halaman panduan)
    ex = "".join(f'<button type="button" class="chip" data-q="{q}">{q}</button>' for q in ("patungan", "lupa password", "kalender", "surat kuasa"))
    sp = (f'<article class="spage"><h1>Cari panduan</h1><p class="lead">Ketik kata kunci, hasil muncul langsung. Pencarian ini hanya mencari di panduan docs.</p>'
          f'<form class="sf" role="search" action="/search.html" method="get" onsubmit="return false"><label class="sr" for="spq">Kata kunci</label>{svg("search", 20)}'
          f'<input id="spq" name="q" type="search" placeholder="Cari: patungan, lupa password, kalender…" autocomplete="off" spellcheck="false" enterkeyhint="search" maxlength="100"></form>'
          f'<div class="sx" id="spex">Coba: {ex}</div>'
          f'<p class="sps" id="spst" role="status" aria-live="polite"></p><ol class="sl" id="spl"></ol>'
          f'<noscript><p class="sps">Pencarian butuh JavaScript. Pakai menu panduan di samping untuk menjelajah.</p></noscript></article>')
    (OUT / "search.html").write_text(layout("Cari panduan", "Cari di semua panduan GoWithDME: ketik kata kunci dan hasil muncul langsung.", "/search.html", sp), encoding="utf-8")

    nf = f'<article><h1>Halaman tidak ditemukan</h1><p class="lead">Alamat ini tidak ada di docs. Mungkin sudah dipindah, atau bagian itu belum selesai ditulis.</p><div class="row" style="display:flex;gap:10px"><a class="btn" href="/">Ke beranda docs</a><button class="btn line" data-search type="button">Cari panduan</button></div></article>'
    (OUT / "404.html").write_text(layout("Tidak ditemukan", "Halaman tidak ditemukan.", "/404", nf), encoding="utf-8")

    (OUT / "assets" / "search-index.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    en_ll, en_problems = build_en(urls, lastmod)
    problems += en_problems
    sm = ['<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{SITE}{u}</loc><lastmod>{lastmod.get(u) or date.today().isoformat()}</lastmod></url>" for u in urls]
    (OUT / "sitemap.xml").write_text("".join(sm) + "</urlset>", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"# {COPYRIGHT} Lisensi: {LICENSE_URL}\nUser-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    # Pernyataan hak cipta yang bisa dibaca mesin: TDMRep (cadangan hak text-and-data-mining), llms.txt, salinan LICENSE
    (OUT / ".well-known").mkdir(exist_ok=True)
    (OUT / ".well-known" / "tdmrep.json").write_text(json.dumps([{"location": "/*", "tdm-reservation": 1, "tdm-policy": LICENSE_URL}], indent=2) + "\n", encoding="utf-8")
    shutil.copy(ROOT / "LICENSE", OUT / "license.txt")
    ll = [f"# Docs GoWithDME", "",
          "> Panduan resmi GoWithDME, portal info konser, festival, dan open trip gunung di Indonesia, plus cari teman jalan dan komunitas per kota. GoWithDME bukan penjual tiket dan bukan penyelenggara acara.", "",
          f"Pemilik: {OWNER}. {COPYRIGHT}",
          f"Kutipan singkat dengan tautan sumber dipersilakan. Penyalinan massal, mirror, dan pelatihan model memerlukan izin tertulis: {LICENSE_URL}",
          "Kontak izin dan hak cipta: admin@gowithdme.com", "",
          "## Situs terkait", "- [Situs utama](https://gowithdme.com/id/): event, gunung, cari teman, komunitas",
          "- [llms.txt situs utama](https://gowithdme.com/llms.txt)", "- [Blog](https://blog.gowithdme.com/)", "- [Artis](https://artis.gowithdme.com/id/)", ""]
    for sec, st, ico, pages in NAV + [DEV]:
        got = [p for p in pages if p[2]]
        if not got: continue
        ll += [f"## {st}"] + [f"- [{t}]({SITE}{url(sec, sl)}): {d}" for sl, t, d in got] + [""]
    (OUT / "llms.txt").write_text("\n".join(ll + en_ll), encoding="utf-8")
    (OUT / "CNAME").write_text("docs.gowithdme.com\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    print(f"{len(index)} halaman ID + {len(EN_PAIRS)} halaman EN dibangun -> {OUT}")
    for p in problems: print("PERIKSA:", p)
    return 1 if problems else 0

if __name__ == "__main__":
    sys.exit(main())

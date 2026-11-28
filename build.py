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
ASSET_V = hashlib.md5(b"".join((ROOT / "assets" / f).read_bytes() for f in ("docs.css", "docs.js"))).hexdigest()[:8]

# (bagian, judul, kunci ikon (lihat SVG), [(slug, judul, deskripsi singkat | None bila belum ditulis)])
NAV = [
 ("mulai", "Mulai", "rocket", [
   ("apa-itu-gowithdme", "Apa itu GoWithDME", "Kenali GoWithDME: portal info konser, festival, dan open trip gunung, plus cari teman jalan. Apa yang kami lakukan dan tidak lakukan."),
   ("daftar-dan-masuk", "Daftar dan masuk", "Cara membuat akun, masuk dengan email atau Google, dan memulihkan password yang lupa."),
   ("tampilan-dan-aplikasi", "Tampilan, mode hemat, dan aplikasi", "Tema terang/gelap, mode tampilan adaptif, memasang GoWithDME sebagai aplikasi, dan memakainya saat offline."),
   ("dea-ai", "Dea AI (asisten)", "Asisten AI GoWithDME: cara membuka dan memakai, pencarian web, lampiran, suara, slide, batas pemakaian, privasi, dan fitur yang segera hadir."),
   ("pertanyaan-umum", "Pertanyaan umum", "Jawaban singkat untuk pertanyaan yang sering muncul tentang akun, ajakan, pesan, privasi, dan tampilan, plus daftar istilah."),
 ]),
 ("event", "Event", "ticket", [
   ("menjelajah-event", "Menjelajah event", "Memahami daftar event: kategori, status (berlangsung, 7 hari ke depan, akan datang), tampilan kisi/daftar, dan event tersimpan."),
   ("filter-dan-lokasi", "Filter dan lokasi", "Menyaring event menurut kota, radius, waktu, harga, dan urutan. Termasuk alamat tautan filter yang bisa dibagikan."),
   ("pencarian", "Pencarian", "Satu kotak cari untuk event, kota, gunung, dan halaman. Pintasan keyboard dan awalan seperti event: dan kota:."),
   ("detail-event", "Membaca detail event", "Arti tiap bagian di kartu detail event: tanggal, harga, line-up, tombol tiket, kalender .ics, peta, dan bagikan."),
   ("artis", "Artis dan pengisi acara", "Direktori artis: cari nama, lihat jadwal tampil, status H-n, dan tombol tiket resmi. Cara memakai daftar artis dan halaman tiap artis."),
   ("ajukan-event", "Mengajukan event", "Panduan mengisi formulir pengajuan event atau open trip, sampai disetujui admin."),
   ("blog-dan-artikel", "Blog dan artikel", "Membaca blog GoWithDME: panduan konser, tips gunung, dan kabar komunitas. Cara mencari, mengurutkan, memberi suka, membagikan, dan berkomentar."),
 ]),
 ("gunung", "Gunung", "mountain", [
   ("open-trip-gunung", "Open trip gunung", "Mencari open trip pendakian, membaca info kuota, kesulitan, dan ketinggian, serta tips memilih penyelenggara."),
   ("checklist-perlengkapan", "Checklist perlengkapan", "Daftar perlengkapan pendakian interaktif: centang yang sudah siap, progres tersimpan otomatis di perangkatmu."),
   ("kalkulator-patungan", "Kalkulator patungan", "Membagi biaya trip dengan adil: cadangan, jasa host, dan pembulatan, lengkap dengan contoh hitungan."),
 ]),
 ("teman", "Cari Teman", "users", [
   ("ikut-ajakan", "Ikut ajakan barengan", "Menemukan ajakan teman jalan, meminta gabung, menunggu persetujuan host, dan memakai Ajakan saya."),
   ("buat-ajakan", "Membuat ajakan", "Menjadi host: membuat ajakan untuk event atau ajakan bebas, mengatur jangkauan, dan menerima atau menolak peserta."),
   ("aman-bertemu", "Aturan dan keamanan", "Aturan kontak WhatsApp, tips aman bertemu pertama kali, dan cara melapor."),
 ]),
 ("komunitas", "Komunitas dan Pesan", "message", [
   ("komunitas-kota", "Komunitas kota", "Papan kiriman per kota (cari teman, tanya info, tips), cara menulis dan membalas, serta grup chat kota."),
   ("pesan", "Pesan antar pengguna", "Mengirim teks, gambar, dan voice note (maks. 5 MB). Pesan hilang dalam 10 menit. Permintaan pesan, blokir, dan lapor."),
 ]),
 ("profil", "Profil dan Privasi", "lock", [
   ("profil", "Profil", "Isi profil, cara mengedit, lencana, dasbor event mendatang dan favorit, serta melihat profil orang lain."),
   ("privasi", "Privasi dan statistik tanpa cookie", "Tiga saklar privasi, daftar pengunjung terakhir, dan penghitung kunjungan anonim tanpa cookie."),
 ]),
 ("tiket", "Pindah Tiket", "swap", [
   ("surat-kuasa", "Surat kuasa pindah tiket", "Membuat surat kuasa atau pernyataan pengalihan tiket (PDF/Word) yang terisi data event dan identitas. Foto KTP dibaca di perangkatmu, tidak diunggah."),
 ]),
 ("penyelenggara", "Penyelenggara", "megaphone", [
   ("poster-dan-hak-cipta", "Poster dan hak cipta", "Aturan unggah poster, pernyataan izin publikasi, siapa pemilik konten, dan cara melapor bila karyamu dipakai tanpa izin."),
   ("iklan-dan-lencana", "Iklan dan lencana", "Paket Listing Komunitas, Sorotan Kota, dan Banner Nasional; cara memesan, tempat tayang, dan label Iklan/Sponsor/Partner/Promo."),
   ("template-blogger", "Template Blogger", "Template Blogger gratis GWM Majalah: cara mengunduh, memasang, mengatur tampilan lewat Mode Atur, dan aturan pemakaiannya."),
 ]),
]

# Di luar menu utama: tampil paling bawah di menu samping, dalam keadaan tertutup.
DEV = ("developer", "Untuk Developer", "terminal", [
 ("untuk-developer", "Untuk Developer", "Khusus yang ingin mencoba situs di komputer sendiri atau membantu memperbaikinya: cara menjalankan, mengubah, mengirim perubahan, dan pembaruan otomatis. Pengguna biasa tidak perlu membaca ini."),
])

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

def url(sec, slug): return f"/{sec}/{slug}/"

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
 ("Syarat", "https://gowithdme.com/id/terms"), ("Privasi", "https://gowithdme.com/id/privacy"),
 ("Hak Cipta", "https://gowithdme.com/id/copyright"), ("Kontak", "https://gowithdme.com/id/bantuan#kontak"),
 ("Sitemap", "/sitemap.xml"),
]
def foot_html():
    links = "".join(f'<a href="{u}">{t}</a>' for t, u in FOOT_LINKS)
    ig = f'<a class="ft-ig" href="https://www.instagram.com/gowithdme" target="_blank" rel="noopener" aria-label="Instagram GoWithDME">{svg("ig", 18)}</a>'
    return f'<footer class="ft"><nav class="ft-n" aria-label="Tautan situs">{links}{ig}</nav><p>© {YEAR} GoWithDME. Poster dan hak cipta milik penyelenggara.</p></footer>'

def layout(title, desc, path, body, toc="", crumb="", extra_head=""):
    canon = SITE + path
    full_title = title if path == "/" else f"{title} — Docs GoWithDME"
    return f"""<!DOCTYPE html>
<html lang="id" data-base="/"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<script>(function(){{var t=null;try{{t=localStorage.getItem("gwm-theme")}}catch(e){{}}if(t!=="dark"&&t!=="light")t=matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light";document.documentElement.setAttribute("data-theme",t)}})()</script>
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}"><link rel="icon" href="{FAVICON}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Docs GoWithDME"><meta property="og:title" content="{html.escape(full_title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{canon}">
<meta name="theme-color" content="#0E5A46">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="/assets/docs.css?v={ASSET_V}">{extra_head}
</head><body>
<a class="skip" href="#isi">Lompat ke isi</a>
<header class="bar">
  <button class="ib menu-btn" id="menuBtn" type="button" aria-label="Buka menu panduan" aria-expanded="false">{svg("menu", 20)}</button>
  <a class="logo" href="/" aria-label="GoWithDME Docs">{LOGO_MARK}{LOGO_WORD}<em>Docs</em></a>
  <span class="sp"></span>
  <button class="sbtn" type="button" data-search aria-label="Cari di panduan">{svg("search", 18)}<span>Cari panduan…</span><kbd>Ctrl K</kbd></button>
  <a class="top-link tl-s" href="/search.html">Search</a>
  <a class="top-link" href="{MAIN}">Ke situs</a>
  <button class="ib" id="themeBtn" type="button" aria-label="Ganti tema terang atau gelap">{svg("moon", 20)}</button>
</header>
<div class="wrap">
<nav class="nav" aria-label="Daftar panduan">
{nav_html(path)}
</nav>
<main id="isi">
{body}
</main>
<aside class="toc" aria-label="Di halaman ini">{toc}</aside>
</div>
{foot_html()}
<dialog class="sd" id="sd" aria-label="Cari panduan"><div class="sp-box"><div class="sp-in">{svg("search", 20)}<input id="sq" type="search" placeholder="Cari: patungan, lupa password, kalender…" autocomplete="off" aria-label="Kata kunci"><kbd>Esc</kbd></div><div class="sp-res" id="sres"></div></div></dialog>
<script src="/assets/docs.js?v={ASSET_V}" defer></script>
</body></html>
"""

def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    for f in (ROOT / "assets").glob("*"):
        shutil.copy(f, OUT / "assets" / f.name)

    flat_main = [(sec, st, ico, slug, t, d) for sec, st, ico, pages in NAV for slug, t, d in pages if d]
    flat = flat_main + [(DEV[0], DEV[1], DEV[2], slug, t, d) for slug, t, d in DEV[3] if d]
    index, urls = [], ["/"]
    problems = []

    for i, (sec, st, ico, slug, title, desc) in enumerate(flat):
        src = ROOT / "content" / sec / f"{slug}.html"
        if not src.exists():
            problems.append(f"isi belum ada: {src}"); continue
        raw = wrap_tables(shortcodes(src.read_text(encoding="utf-8")))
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
                f"{raw}{fb}{pn}</article>")
        out = OUT / sec / slug / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(layout(title, desc, u, body, toc), encoding="utf-8")
        urls.append(u)
        index.append({"u": u, "t": title, "s": st, "d": desc, "h": [h for _, h in heads], "b": text_of(raw)[:6000]})
        # cek tautan internal
        for m in re.finditer(r'href="(/[^"#]*)', raw):
            tgt = m.group(1)
            if tgt.startswith("/assets"): continue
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
    (OUT / "index.html").write_text(layout("Panduan GoWithDME", "Panduan resmi GoWithDME: cara memakai portal info konser, festival, dan open trip gunung, mencari teman jalan, dan mengajukan event.", "/", home), encoding="utf-8")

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
    sm = ['<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"<url><loc>{SITE}{u}</loc><lastmod>{date.today().isoformat()}</lastmod></url>" for u in urls]
    (OUT / "sitemap.xml").write_text("".join(sm) + "</urlset>", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    (OUT / "CNAME").write_text("docs.gowithdme.com\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    print(f"{len(index)} halaman dibangun -> {OUT}")
    for p in problems: print("PERIKSA:", p)
    return 1 if problems else 0

if __name__ == "__main__":
    sys.exit(main())

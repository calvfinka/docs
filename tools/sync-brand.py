#!/usr/bin/env python3
"""Sinkronkan aset brand dari repo situs utama (gowithdme) ke docs, lalu buat ulang halaman galeri.

Pakai:  python3 tools/sync-brand.py ../gowithdme        # path repo situs utama
        python3 tools/sync-brand.py --pages             # hanya buat ulang halaman galeri (ID + EN) dari aset yang sudah ada
        python3 build.py                                # lalu build docs seperti biasa

Yang dikerjakan (hanya Python 3 standar):
  1. Mengambil ikon gw-* dari src/_icons.html -> assets/brand/icons/<id>.svg (warna tema diganti warna bawaan, jadi aman dibuka di Figma/Illustrator).
  2. Menyalin logo, ikon aplikasi, favicon, dan gambar OG dari assets/ situs utama -> assets/brand/.
  3. Membuat assets/brand/gowithdme-brand-kit.zip (semuanya sekali unduh).
  4. Menulis content/hak-cipta/aset-brand.html dan content-en/hak-cipta/aset-brand.html (halaman pratinjau + unduh). Jangan edit halaman itu dengan tangan; ubah skrip ini.
"""
import html, re, shutil, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES_ONLY = "--pages" in sys.argv
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
SRC = Path(ARGS[0] if ARGS else ROOT.parent / "gowithdme").resolve()
BRAND = ROOT / "assets" / "brand"
ICONS = BRAND / "icons"
ZIP = BRAND / "gowithdme-brand-kit.zip"
COPY = "© 2026 Kalfin Agus Setiawan · GoWithDME. Seluruh hak dilindungi. All rights reserved. Pemakaian: https://docs.gowithdme.com/hak-cipta/nama-dan-logo/"
TODAY = __import__("datetime").date.today().isoformat()

if not PAGES_ONLY:
    if not (SRC / "src" / "_icons.html").exists():
        sys.exit(f"Tidak menemukan {SRC}/src/_icons.html. Beri path repo situs utama sebagai argumen.")

    # ---- 1. ikon gw-* ----
    raw = (SRC / "src" / "_icons.html").read_text(encoding="utf-8")
    syms = re.findall(r'<symbol id="(gw-[\w-]+)" viewBox="([^"]+)">(.*?)</symbol>', raw, re.S)
    assert syms, "ikon gw-* tidak ditemukan"
    shutil.rmtree(ICONS, ignore_errors=True); ICONS.mkdir(parents=True)
    icons = []
    for sid, vb, inner in syms:
        t = re.search(r"<title>(.*?)</title>", inner)
        title = html.unescape(t.group(1)) if t else sid[3:].title()
        body = re.sub(r"<title>.*?</title>", "", inner)
        body = re.sub(r"var\(--[\w-]+,\s*([^)]+)\)", r"\1", body)
        assert "var(" not in body, sid
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="96" height="96" role="img" aria-label="{html.escape(title)}">\n'
               f'<title>{html.escape(title)}</title>\n<!-- {COPY} -->\n{body}\n</svg>\n')
        (ICONS / f"{sid}.svg").write_text(svg, encoding="utf-8")
        icons.append((sid, title))

    # ---- 2. logo dan ikon aplikasi ----
    FILES = ["favicon.svg", "favicon-32.png", "favicon.ico", "apple-touch-icon.png", "icon-192.png", "icon-maskable-512.png", "og-image.png", "og-image-en.png"]
    for f in FILES:
        shutil.copy(SRC / "assets" / f, BRAND / f)
    # logo.svg situs utama = logo-mark docs (warna docs dipertahankan); icon-512.png docs dipertahankan (bernotasi hak cipta)

    # ---- 3. paket zip ----
    KIT = ["logo-mark.svg", "logo-mint.svg", "icon-512.png"] + FILES
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for f in KIT: z.write(BRAND / f, f"gowithdme-brand-kit/{f}")
        for sid, _ in icons: z.write(ICONS / f"{sid}.svg", f"gowithdme-brand-kit/icons/{sid}.svg")
        z.writestr("gowithdme-brand-kit/BACA-DULU.txt",
                   f"{COPY}\n\nBoleh dipakai tanpa diubah (warna, proporsi, bentuk). Dilarang menyiratkan kerja sama atau afiliasi yang tidak ada.\n"
                   "Aturan lengkap: https://docs.gowithdme.com/hak-cipta/nama-dan-logo/\n")
    kb = ZIP.stat().st_size // 1024

else:
    # mode --pages: pakai aset yang sudah ada di assets/brand/
    icons = []
    for f in sorted(ICONS.glob("gw-*.svg")):
        t = re.search(r"<title>(.*?)</title>", f.read_text(encoding="utf-8"))
        icons.append((f.stem, html.unescape(t.group(1)) if t else f.stem[3:].title()))
    assert icons, "assets/brand/icons kosong. Jalankan dulu tanpa --pages."
    # pertahankan urutan ikon dari halaman galeri yang sudah ada (urutan aslinya mengikuti situs utama)
    _old = ROOT / "content" / "hak-cipta" / "aset-brand.html"
    if _old.exists():
        _order = {sid: i for i, sid in enumerate(re.findall(r"<code>(gw-[\w-]+)</code>", _old.read_text(encoding="utf-8")))}
        icons.sort(key=lambda it: (_order.get(it[0], len(_order)), it[0]))
    kb = ZIP.stat().st_size // 1024

# ---- 4. halaman galeri ----
def card(href, name, note, dark=False, w=None, prev=None):
    dim = f' width="{w}" height="{w}"' if w else ""
    return (f'<figure class="ac"><div class="ap{" dk" if dark else ""}"><img src="{prev or href}" alt="{html.escape(name)}"{dim} loading="lazy"></div>'
            f'<figcaption><strong>{html.escape(name)}</strong><span>{html.escape(note)}</span>'
            f'<div><a href="{href}" download>Unduh</a> · <a href="{href}" target="_blank" rel="noopener">Buka</a></div></figcaption></figure>')

B = "/assets/brand/"
logos = "".join([
    card(B + "logo-mark.svg", "logo-mark.svg", "Kotak hijau tua · latar terang · SVG", w=96),
    card(B + "logo-mint.svg", "logo-mint.svg", "Kotak hijau muda · latar gelap · SVG", dark=True, w=96),
    card(B + "favicon.svg", "favicon.svg", "Versi favicon · SVG", w=96),
])
apps = "".join([
    card(B + "icon-512.png", "icon-512.png", "Ikon aplikasi 512 px", w=96),
    card(B + "icon-192.png", "icon-192.png", "Ikon aplikasi 192 px", w=96),
    card(B + "icon-maskable-512.png", "icon-maskable-512.png", "Ikon maskable (area aman) 512 px", w=96),
    card(B + "apple-touch-icon.png", "apple-touch-icon.png", "Ikon layar utama iOS 180 px", w=96),
    card(B + "favicon-32.png", "favicon-32.png", "Favicon 32 px", w=64),
    card(B + "favicon.ico", "favicon.ico", "Favicon ICO (pratinjau PNG)", w=64, prev=B + "favicon-32.png"),
])
og = "".join(f'<figure class="ac wide"><div class="ap"><img src="{B}{f}" alt="{n}" loading="lazy"></div><figcaption><strong>{f}</strong><span>{n} · 1200 × 630</span>'
             f'<div><a href="{B}{f}" download>Unduh</a> · <a href="{B}{f}" target="_blank" rel="noopener">Buka</a></div></figcaption></figure>'
             for f, n in (("og-image.png", "Pratinjau tautan (Indonesia)"), ("og-image-en.png", "Pratinjau tautan (English)")))
grid = "".join(f'<a class="ic" href="{B}icons/{sid}.svg" download title="Unduh {sid}.svg"><img src="{B}icons/{sid}.svg" alt="{html.escape(t)}" width="48" height="48" loading="lazy"><span>{html.escape(t)}</span><code>{sid}</code></a>'
               for sid, t in icons)

page = f"""<!--updated:{TODAY}-->
<!-- Dibuat otomatis oleh tools/sync-brand.py. Jangan edit dengan tangan. -->
<p>Halaman ini berisi logo, ikon aplikasi, gambar pratinjau tautan, dan <strong>icon pack GoWithDME ({len(icons)} ikon)</strong>. Semuanya bisa dilihat langsung di sini dan diunduh satu per satu, atau sekaligus dalam satu paket.</p>

<div class="dlall"><a class="ui btn" href="{B}gowithdme-brand-kit.zip" download>Unduh semua (.zip, {kb} KB)</a>
<span>Isi paket: logo, ikon aplikasi, favicon, gambar OG, dan seluruh icon pack dalam SVG.</span></div>

[[warn Baca aturan pakainya dulu]]Aset ini milik GoWithDME. Pakai <strong>tanpa diubah</strong> (warna, proporsi, bentuk). Jangan menyiratkan kerja sama atau afiliasi yang tidak ada. Aturan lengkap ada di <a href="/hak-cipta/nama-dan-logo/">Penggunaan nama dan logo</a> dan <a href="/hak-cipta/lisensi-docs-dan-aset/">Lisensi docs dan aset</a>.[[/warn]]

<h2>Logo</h2>
<div class="ag">{logos}</div>
<div class="tw"><table>
<tr><th>Warna</th><th>Kode</th></tr>
<tr><td>Hijau tua</td><td><code>#0E5A46</code></td></tr>
<tr><td>Hijau muda</td><td><code>#4FC9A4</code></td></tr>
<tr><td>Oranye</td><td><code>#E4501A</code></td></tr>
</table></div>

<h2>Ikon aplikasi dan favicon</h2>
<div class="ag">{apps}</div>

<h2>Gambar pratinjau tautan (OG)</h2>
<p>Gambar yang muncul saat tautan GoWithDME dibagikan di WhatsApp, Telegram, X, atau Facebook.</p>
<div class="ag w2">{og}</div>

<h2 id="icon-pack">Icon pack GoWithDME</h2>
<p>{len(icons)} ikon layanan GoWithDME dalam SVG, dipakai di menu <em>Semua layanan</em>. Klik ikon untuk mengunduh berkasnya. Warna bawaan sudah tertanam, jadi bisa dibuka di Figma, Illustrator, atau Inkscape.</p>
<div class="ig">{grid}</div>
[[note Yang tidak termasuk]]Logo platform lain (Instagram, WhatsApp, Facebook, Discord, X, GitHub, Google) milik pemiliknya masing-masing, dan ikon antarmuka umum memakai lisensi sendiri (lihat <a href="/hak-cipta/lisensi-docs-dan-aset/">lisensi aset</a>). Keduanya tidak ada di paket ini.[[/note]]

<h2>Memperbarui halaman ini</h2>
<p>Aset diambil dari repo situs utama. Setelah menambah atau mengubah ikon di sana, jalankan <code>python3 tools/sync-brand.py ../gowithdme</code> di repo docs, lalu <code>python3 build.py</code>. Halaman, berkas unduhan, dan paket zip ikut diperbarui.</p>
"""
(ROOT / "content" / "hak-cipta" / "aset-brand.html").write_text(page, encoding="utf-8")

# ---- 5. halaman galeri versi Inggris ----
# Nama ikon dalam bahasa Inggris (kunci = id ikon). Ikon baru yang belum terdaftar memakai judul aslinya.
ICON_EN = {
    "gw-event": "Events", "gw-konser": "Concerts", "gw-gunung": "Hiking", "gw-pameran": "Exhibitions", "gw-artis": "Artists",
    "gw-simpan": "Saved", "gw-riwayat": "History", "gw-statistik": "Statistics", "gw-teman": "Buddies", "gw-komunitas": "Community",
    "gw-blog": "Blog", "gw-ajukan": "Submit", "gw-deals": "Deals", "gw-promo": "Promo", "gw-packing": "Packing",
    "gw-patungan": "Cost splitter", "gw-cuaca": "Weather", "gw-kota": "City", "gw-cari": "Search", "gw-profil": "Profile",
    "gw-pesan": "Messages", "gw-bantuan": "Help", "gw-ai": "Dea AI", "gw-pasang": "Install app", "gw-bagikan": "Share",
    "gw-tiket": "Tickets", "gw-logistik": "Logistics", "gw-ransel": "Backpack", "gw-waktu": "Time",
}
def card_en(href, name, note, dark=False, w=None, prev=None):
    dim = f' width="{w}" height="{w}"' if w else ""
    return (f'<figure class="ac"><div class="ap{" dk" if dark else ""}"><img src="{prev or href}" alt="{html.escape(name)}"{dim} loading="lazy"></div>'
            f'<figcaption><strong>{html.escape(name)}</strong><span>{html.escape(note)}</span>'
            f'<div><a href="{href}" download>Download</a> · <a href="{href}" target="_blank" rel="noopener">Open</a></div></figcaption></figure>')
logos_en = "".join([
    card_en(B + "logo-mark.svg", "logo-mark.svg", "Dark green square · for light backgrounds · SVG", w=96),
    card_en(B + "logo-mint.svg", "logo-mint.svg", "Light green square · for dark backgrounds · SVG", dark=True, w=96),
    card_en(B + "favicon.svg", "favicon.svg", "Favicon version · SVG", w=96),
])
apps_en = "".join([
    card_en(B + "icon-512.png", "icon-512.png", "App icon 512 px", w=96),
    card_en(B + "icon-192.png", "icon-192.png", "App icon 192 px", w=96),
    card_en(B + "icon-maskable-512.png", "icon-maskable-512.png", "Maskable icon (safe area) 512 px", w=96),
    card_en(B + "apple-touch-icon.png", "apple-touch-icon.png", "iOS home screen icon 180 px", w=96),
    card_en(B + "favicon-32.png", "favicon-32.png", "Favicon 32 px", w=64),
    card_en(B + "favicon.ico", "favicon.ico", "Favicon ICO (PNG preview)", w=64, prev=B + "favicon-32.png"),
])
og_en = "".join(f'<figure class="ac wide"><div class="ap"><img src="{B}{f}" alt="{n}" loading="lazy"></div><figcaption><strong>{f}</strong><span>{n} · 1200 × 630</span>'
                f'<div><a href="{B}{f}" download>Download</a> · <a href="{B}{f}" target="_blank" rel="noopener">Open</a></div></figcaption></figure>'
                for f, n in (("og-image.png", "Link preview (Indonesian)"), ("og-image-en.png", "Link preview (English)")))
grid_en = "".join(f'<a class="ic" href="{B}icons/{sid}.svg" download title="Download {sid}.svg"><img src="{B}icons/{sid}.svg" alt="{html.escape(ICON_EN.get(sid, t))}" width="48" height="48" loading="lazy"><span>{html.escape(ICON_EN.get(sid, t))}</span><code>{sid}</code></a>'
                  for sid, t in icons)

page_en = f"""<!--updated:{TODAY}-->
<!-- Dibuat otomatis oleh tools/sync-brand.py. Jangan edit dengan tangan. -->
<p>This page has the logo, app icons, link preview images, and the <strong>GoWithDME icon pack ({len(icons)} icons)</strong>. Everything can be previewed right here and downloaded one by one, or all at once in a single package.</p>

<div class="dlall"><a class="ui btn" href="{B}gowithdme-brand-kit.zip" download>Download all (.zip, {kb} KB)</a>
<span>Package contents: logos, app icons, favicons, OG images, and the whole icon pack in SVG.</span></div>

[[warn Read the usage rules first]]These assets belong to GoWithDME. Use them <strong>unaltered</strong> (colors, proportions, shape). Do not imply a partnership or affiliation that does not exist. The full rules are in <a href="/en/hak-cipta/nama-dan-logo/">Using the name and logo</a> and <a href="/en/hak-cipta/lisensi-docs-dan-aset/">Docs and assets license</a>.[[/warn]]

<h2>Logo</h2>
<div class="ag">{logos_en}</div>
<div class="tw"><table>
<tr><th>Color</th><th>Code</th></tr>
<tr><td>Dark green</td><td><code>#0E5A46</code></td></tr>
<tr><td>Light green</td><td><code>#4FC9A4</code></td></tr>
<tr><td>Orange</td><td><code>#E4501A</code></td></tr>
</table></div>

<h2>App icons and favicons</h2>
<div class="ag">{apps_en}</div>

<h2>Link preview images (OG)</h2>
<p>The image that appears when a GoWithDME link is shared on WhatsApp, Telegram, X, or Facebook.</p>
<div class="ag w2">{og_en}</div>

<h2 id="icon-pack">GoWithDME icon pack</h2>
<p>{len(icons)} GoWithDME service icons in SVG, used in the <em>All services</em> menu. Click an icon to download its file. The default colors are embedded, so they open in Figma, Illustrator, or Inkscape.</p>
<div class="ig">{grid_en}</div>
[[note What is not included]]Other platforms' logos (Instagram, WhatsApp, Facebook, Discord, X, GitHub, Google) belong to their respective owners, and common interface icons have their own license (see the <a href="/en/hak-cipta/lisensi-docs-dan-aset/">assets license</a>). Neither is in this package.[[/note]]

<h2>Updating this page</h2>
<p>The assets come from the main site's repo. After adding or changing icons there, run <code>python3 tools/sync-brand.py ../gowithdme</code> in the docs repo, then <code>python3 build.py</code>. The page, the download files, and the zip package are updated together. To rebuild only the gallery pages from the assets already in this repo, run <code>python3 tools/sync-brand.py --pages</code>.</p>
"""
(ROOT / "content-en" / "hak-cipta").mkdir(parents=True, exist_ok=True)
(ROOT / "content-en" / "hak-cipta" / "aset-brand.html").write_text(page_en, encoding="utf-8")
print(f"OK: {len(icons)} ikon, zip {kb} KB, halaman content/hak-cipta/aset-brand.html + content-en/hak-cipta/aset-brand.html")

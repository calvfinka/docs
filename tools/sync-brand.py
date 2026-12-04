#!/usr/bin/env python3
"""Sinkronkan aset brand dari repo situs utama (gowithdme) ke docs, lalu buat ulang halaman galeri.

Pakai:  python3 tools/sync-brand.py ../gowithdme        # path repo situs utama
        python3 build.py                                # lalu build docs seperti biasa

Yang dikerjakan (hanya Python 3 standar):
  1. Mengambil ikon gw-* dari src/_icons.html -> assets/brand/icons/<id>.svg (warna tema diganti warna bawaan, jadi aman dibuka di Figma/Illustrator).
  2. Menyalin logo, ikon aplikasi, favicon, dan gambar OG dari assets/ situs utama -> assets/brand/.
  3. Membuat assets/brand/gowithdme-brand-kit.zip (semuanya sekali unduh).
  4. Menulis content/hak-cipta/aset-brand.html (halaman pratinjau + unduh). Jangan edit halaman itu dengan tangan; ubah skrip ini.
"""
import html, re, shutil, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT.parent / "gowithdme").resolve()
BRAND = ROOT / "assets" / "brand"
ICONS = BRAND / "icons"
ZIP = BRAND / "gowithdme-brand-kit.zip"
COPY = "© 2026 Kalfin Agus Setiawan · GoWithDME. Seluruh hak dilindungi. All rights reserved. Pemakaian: https://docs.gowithdme.com/hak-cipta/nama-dan-logo/"
TODAY = __import__("datetime").date.today().isoformat()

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
print(f"OK: {len(icons)} ikon, zip {kb} KB, halaman content/hak-cipta/aset-brand.html")

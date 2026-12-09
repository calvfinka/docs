#!/usr/bin/env bash
# patch.sh - pasang patch zip ke repo, build, commit, push, lalu hapus zip yang sudah ke-push.
#
# Pakai (dari folder repo, mis. di Codespaces):
#   bash patch.sh            # proses semua *.zip di folder repo (hanya tingkat teratas)
#   bash patch.sh file.zip   # proses zip tertentu
#   bash patch.sh --clean    # hanya hapus zip yang isinya SUDAH sama dengan yang di GitHub
#   bash patch.sh --dedupe   # hapus berkas duplikat yang belum di-commit: "nama (1).ext", "nama (2)"
#   bash patch.sh --dry      # tampilkan rencana saja, tidak mengubah apa pun
#
# Aturan keamanan:
#   - Zip HANYA dihapus bila setiap berkas di dalamnya sudah identik dengan versi di GitHub (upstream).
#   - Bila build gagal, perubahan dari zip itu dibatalkan dan zip dibiarkan.
#   - Berkas dalam zip menimpa berkas lama di jalur yang sama, jadi tidak ada salinan ganda.
#   - Folder pembungkus tunggal (mis. docs-main/) dibuang otomatis agar tidak jadi docs-main/docs-main.

set -u
BUILD_CMD="${BUILD_CMD:-python3 build.py}"   # kosongkan (BUILD_CMD=) untuk melewati build
DRY=0; MODE=apply; ZIPS=()

for a in "$@"; do
  case "$a" in
    --dry) DRY=1 ;;
    --clean) MODE=clean ;;
    --dedupe) MODE=dedupe ;;
    -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
    *.zip) ZIPS+=("$a") ;;
    *) echo "Argumen tidak dikenal: $a"; exit 2 ;;
  esac
done

ROOT=$(git rev-parse --show-toplevel 2>/dev/null) || { echo "Jalankan di dalam repo git."; exit 1; }
cd "$ROOT" || exit 1
command -v unzip >/dev/null || { echo "unzip belum terpasang."; exit 1; }
REPO=$(basename "$ROOT")
BRANCH=$(git rev-parse --abbrev-ref HEAD)
UP=$(git rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null || true)
[ -n "$UP" ] || { echo "Branch $BRANCH belum punya upstream. Jalankan: git push -u origin $BRANCH"; exit 1; }

say() { printf '%s\n' "$*"; }
run() { if [ "$DRY" = 1 ]; then say "  [dry] $*"; else "$@"; fi; }

# --- Hapus duplikat yang belum di-commit ---
dedupe() {
  local n=0 f
  while IFS= read -r f; do
    case "$f" in
      *" ("[0-9]*")"*|*" - Copy"*|*" copy"*|*"(1)."*|*"(2)."*)
        say "  duplikat: $f"; run rm -rf -- "$f"; n=$((n+1)) ;;
    esac
  done < <(git ls-files --others --exclude-standard)
  say "Duplikat belum-commit ditangani: $n"
}

# --- Ekstrak zip ke folder sementara, kembalikan awalan folder pembungkus yang dibuang ---
extract() {  # $1 zip, $2 tmpdir
  local z="$1" tmp="$2"
  # tolak jalur berbahaya
  if unzip -Z1 "$z" | grep -Eq '(^/|(^|/)\.\.(/|$))'; then say "  DITOLAK: jalur berbahaya di $z" >&2; return 1; fi
  unzip -q -o "$z" -d "$tmp" || return 1
  rm -rf "$tmp/__MACOSX"; find "$tmp" -name '.DS_Store' -delete
  # buang folder pembungkus tunggal bernama *-main, nama repo, atau nama zip
  local entries; entries=$(ls -A "$tmp")
  if [ "$(printf '%s\n' "$entries" | wc -l)" = 1 ] && [ -d "$tmp/$entries" ]; then
    local zb; zb=$(basename "$z" .zip)
    case "$entries" in
      *-main|*-master|"$REPO"|"$zb") say "  folder pembungkus dibuang: $entries/" >&2; echo "$entries"; return 0 ;;
    esac
  fi
  echo ""
}

# --- Apakah semua berkas di tmp sudah identik dengan upstream? ---
applied_upstream() {  # $1 dir
  local d="$1" f rel
  while IFS= read -r f; do
    rel="${f#$d/}"
    git cat-file -e "$UP:$rel" 2>/dev/null || return 1
    git show "$UP:$rel" | cmp -s - "$f" || return 1
  done < <(find "$d" -type f)
  return 0
}

stage_dir() {  # $1 zip -> menaruh isi (tanpa pembungkus) ke $STAGE
  local z="$1" tmp wrap
  tmp=$(mktemp -d); wrap=$(extract "$z" "$tmp"); local rc=$?
  [ "$rc" = 0 ] || { rm -rf "$tmp"; return 1; }
  STAGE="$tmp${wrap:+/$wrap}"; STAGE_TMP="$tmp"
}

clean_zip() {
  local z="$1"
  stage_dir "$z" || return 1
  if applied_upstream "$STAGE"; then
    say "  $z sudah ada di GitHub -> dihapus"; run rm -f -- "$z"
  else
    say "  $z belum seluruhnya ada di GitHub -> dibiarkan"
  fi
  rm -rf "$STAGE_TMP"
}

apply_zip() {
  local z="$1"
  say "== $z"
  stage_dir "$z" || { say "  gagal membuka zip, dilewati"; return 1; }

  # berkas duplikat di dalam zip (mis. "nama (1).html") dilewati
  local skipped=0 f
  while IFS= read -r f; do
    case "$(basename "$f")" in
      *" ("[0-9]*")"*|*" - Copy"*|*" copy"*) say "  dilewati (duplikat): ${f#$STAGE/}"; rm -f "$f"; skipped=$((skipped+1)) ;;
    esac
  done < <(find "$STAGE" -type f)
  # jangan pernah menimpa .git atau hasil build
  rm -rf "$STAGE/.git" "$STAGE/dist" "$STAGE/node_modules"

  if [ -z "$(find "$STAGE" -type f)" ]; then say "  zip kosong, dilewati"; rm -rf "$STAGE_TMP"; return 1; fi

  if [ "$DRY" = 1 ]; then
    say "  akan menimpa/menambah:"; (cd "$STAGE" && find . -type f | sed 's#^\./#    #')
    rm -rf "$STAGE_TMP"; return 0
  fi

  # cadangan keadaan awal berkas yang akan disentuh (untuk batal bila build gagal)
  local list; list=$(cd "$STAGE" && find . -type f | sed 's#^\./##')
  local backup; backup=$(mktemp -d)
  while IFS= read -r f; do
    if [ -e "$f" ]; then mkdir -p "$backup/$(dirname "$f")"; cp -a "$f" "$backup/$f"; else echo "$f" >> "$backup/.baru"; fi
  done <<< "$list"

  cp -a "$STAGE"/. "$ROOT"/
  rm -rf "$STAGE_TMP"

  if [ -n "$BUILD_CMD" ]; then
    say "  build: $BUILD_CMD"
    if ! $BUILD_CMD >/tmp/patch-build.log 2>&1; then
      say "  BUILD GAGAL, perubahan dibatalkan. Log: /tmp/patch-build.log"; tail -n 5 /tmp/patch-build.log
      while IFS= read -r f; do [ -e "$backup/$f" ] && cp -a "$backup/$f" "$f"; done <<< "$list"
      [ -f "$backup/.baru" ] && while IFS= read -r f; do rm -f -- "$f"; done < "$backup/.baru"
      rm -rf "$backup"; return 1
    fi
  fi
  rm -rf "$backup"

  # stage hanya berkas dari zip (hasil build seperti dist/ tidak ikut)
  while IFS= read -r f; do git add -- "$f"; done <<< "$list"
  if git diff --cached --quiet; then
    say "  tidak ada perubahan (sudah terpasang sebelumnya)"
  else
    git commit -q -m "Patch dari $(basename "$z")" || return 1
    say "  commit dibuat"
  fi
  return 0
}

# ====== Jalankan ======
if [ "$MODE" = dedupe ]; then dedupe; exit 0; fi

if [ "${#ZIPS[@]}" = 0 ]; then
  while IFS= read -r z; do ZIPS+=("$z"); done < <(find . -maxdepth 1 -type f -name '*.zip' -printf '%P\n' | sort)
fi
if [ "${#ZIPS[@]}" = 0 ]; then say "Tidak ada zip di $ROOT."; exit 0; fi

git fetch -q || say "(peringatan: git fetch gagal, memakai data lokal)"

if [ "$MODE" = clean ]; then
  for z in "${ZIPS[@]}"; do clean_zip "$z"; done
  exit 0
fi

OKZ=()
for z in "${ZIPS[@]}"; do
  if apply_zip "$z"; then OKZ+=("$z"); fi
done
[ "$DRY" = 1 ] && exit 0
[ "${#OKZ[@]}" = 0 ] && { say "Tidak ada zip yang berhasil dipasang."; exit 1; }

say "== push"
if git push -q; then
  git fetch -q
  for z in "${OKZ[@]}"; do clean_zip "$z"; done
  dedupe
  say "Selesai."
else
  say "PUSH GAGAL. Zip dibiarkan. Coba: git pull --rebase lalu jalankan bash patch.sh lagi."
  exit 1
fi
chmod +x patch.sh
rm patch.sh

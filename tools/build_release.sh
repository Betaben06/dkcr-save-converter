#!/usr/bin/env bash
# Baut die Release-Exe und packt das Release-Paket in dist/.
# Voraussetzungen: Git Bash, cargo, sha256sum und zip oder Python 3.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

VERSION="$(sed -n 's/^version = "\(.*\)"/\1/p' app/Cargo.toml | head -n 1)"
[ -n "$VERSION" ] || { echo "Version nicht gefunden"; exit 1; }
EXE="DKCR-Save-Konverter.exe"
ZIP="DKCR-Save-Konverter-v${VERSION}-win64.zip"

echo "Baue Version ${VERSION} ..."
(cd app && cargo build --release)

STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT

rm -rf dist
mkdir -p dist
cp "app/target/release/${EXE}" "dist/${EXE}"
cp "app/target/release/${EXE}" LICENSE NOTICE.md README.md SECURITY.md "$STAGE/"
cp -r docs "$STAGE/"

if command -v zip >/dev/null 2>&1; then
  (cd "$STAGE" && zip -q -r -9 "${ROOT}/dist/${ZIP}" "${EXE}" LICENSE NOTICE.md README.md SECURITY.md docs)
else
  # Windows hat oft kein zip: Python zipfile nutzt immer Vorwärtsschrägstriche.
  if command -v py >/dev/null 2>&1; then PY=(py -3); else PY=("$(command -v python3 || command -v python)"); fi
  "${PY[@]}" - "$STAGE" "${ROOT}/dist/${ZIP}" <<'PYEOF'
import os, sys, zipfile
stage, out = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for base, dirs, files in os.walk(stage):
        dirs.sort()
        for name in sorted(files):
            full = os.path.join(base, name)
            z.write(full, os.path.relpath(full, stage).replace(os.sep, "/"))
PYEOF
fi
(cd dist && sha256sum "${EXE}" "${ZIP}" > SHA256SUMS.txt)

echo "Fertig:"
ls -la dist
cat dist/SHA256SUMS.txt

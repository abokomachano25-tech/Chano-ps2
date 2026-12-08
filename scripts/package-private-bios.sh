#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "Usage: $0 /path/to/SCPH-70004_BIOS_V12_PAL_200.BIN" >&2
  exit 2
fi

SOURCE="$1"
EXPECTED_NAME="SCPH-70004_BIOS_V12_PAL_200.BIN"
DEST="external/ametrine/app/src/main/assets/bios/$EXPECTED_NAME"

if [[ ! -f "$SOURCE" ]]; then
  echo "BIOS introuvable: $SOURCE" >&2
  exit 1
fi

if [[ "$(basename "$SOURCE")" != "$EXPECTED_NAME" ]]; then
  echo "Le fichier doit s'appeler exactement $EXPECTED_NAME" >&2
  exit 1
fi

SIZE="$(wc -c < "$SOURCE" | tr -d ' ')"
if [[ "$SIZE" != "4194304" ]]; then
  echo "Taille inattendue: $SIZE octets (4 194 304 attendus)." >&2
  exit 1
fi

if [[ ! -d "external/ametrine/app/src/main" ]]; then
  echo "Sources Ametrine absentes. Clone le dépôt avec ses sous-modules récursifs." >&2
  exit 1
fi

mkdir -p "$(dirname "$DEST")"
install -m 600 "$SOURCE" "$DEST"
echo "BIOS personnel ajouté aux assets privés de CHANO ps2."
echo "Compile localement avec : cd external/ametrine && ./gradlew :app:assembleDebug"
echo "Ne publie jamais le fichier BIOS dans Git."

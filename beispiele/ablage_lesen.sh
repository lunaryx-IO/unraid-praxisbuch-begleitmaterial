#!/bin/bash
# Nur im dokumentierten Unraid-Labor. Liest die Testdatei und zeigt die Prüfsumme an.
set -eu
relativ='kurs/Lesetest Grüße.txt'
anzahl=0
for basis in /mnt/disk1 /mnt/disk2 /mnt/apps; do
  datei="$basis/$relativ"
  if [ -f "$datei" ]; then
    printf 'Gefunden: %s\n' "$datei"
    sha256sum -- "$datei"
    anzahl=$((anzahl + 1))
  fi
done
if [ "$anzahl" -ne 1 ]; then
  printf 'Abweichung: %s direkte Fundstellen. Nur lesend klären.\n' "$anzahl" >&2
  exit 2
fi

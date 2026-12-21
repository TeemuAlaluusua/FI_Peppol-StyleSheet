#!/bin/sh
# Hakee OpenPEPPOLin viralliset esimerkkisanomat laajempaa renderöintitestiä varten
# kansioon tests/peppol-esimerkit. Käyttö:
#   ./tools/hae_peppol_esimerkit.sh
#   python3 tools/verify_fi.py --samples tests/peppol-esimerkit
set -e
cd "$(dirname "$0")/.."
mkdir -p tests/peppol-esimerkit
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

for repo in peppol-bis-invoice-3 poacc-upgrade-3; do
    git clone --quiet --depth 1 --filter=blob:none --no-checkout \
        "https://github.com/OpenPEPPOL/$repo.git" "$tmp/$repo"
    git -C "$tmp/$repo" sparse-checkout init --no-cone
    git -C "$tmp/$repo" sparse-checkout set "/rules/examples/"
    git -C "$tmp/$repo" checkout --quiet
    find "$tmp/$repo/rules/examples" -name '*.xml' -exec cp {} tests/peppol-esimerkit/ \;
done
ls tests/peppol-esimerkit/*.xml | wc -l
echo "Valmis: tests/peppol-esimerkit/"

# Muutosloki

## 5.0 (21.12.2026) — termistö yhtenäistetty Varasto-hankkeen katselmointiin, koodilistat kokonaan suomeksi

Lähde: Varasto-hankkeen käännöstyökirja 18.12.2026, jossa kielitiedostojen termit ja koodilistat on
katselmoitu ammattikäännöstä (Acolad) vasten: katselmoinnin ehdotus on ensisijainen, muuten Acoladin
termi, paitsi missä katselmointi toteaa sen virheelliseksi tai harhaanjohtavaksi. Pelkkä kirjainkokoero
ei muuttanut nykyistä arvoa.

### Otsikkotermit (Headlines-BT): 31 termiä ja 6 lyhytotsikkoa muuttui

- "Maan osa-alue" → **"Maakunta"** (14 termiä tilaus-, lähetys- ja luettelosanomissa)
- "Liiketoimintaprosessin tyypin tunnus" → **"tunniste"** (3 sanomaa)
- BT-6: "Arvonlisäveron kirjanpitovaluutan koodi" → **"ALV:n kirjanpitovaluutta"**
- BT-113: "Maksettu summa" → **"Ennakkoon maksettu summa"**
- "Liitetty asiakirja" → **"Liitteenä oleva asiakirja"**, lyhytotsikko "Liite" (lasku, lähetysilmoitus)
- Varastointiraja-arvot → **"Pienin/Suurin sallittu säilytyslämpötila tai -kosteus"**
- "Tuotteen parasta ennen -päivä" → **"Nimikkeen parasta ennen ‑päiväys"**
- Yksittäisiä: "Merkintä kaupintamyyntitilauksesta", "Yhteystiedot" (tir16/Order-yhteystiedot),
  "Mittatyypin tunnus" (tir19-104), tuoteluettelon lisäominaisuustermit; BT-29 ja BT-60 saivat
  lyhytotsikon "Tunnus"

### Koodilistat: 2 609 koodinimeä päivitetty — kaikilla 3 380 koodilla on nyt suomenkielinen nimi

- **UNECE (yksiköt ja pakkaukset): 1 869 uutta nimeä** — mittayksiköt UN/ECE Rec 20 -tunnuksin
  (esim. kWh, mg/m³), pakkaustyypit EU:n pakkauskoodiluettelon (EUVL 2013/524/EU) mukaan
- **UNCL1153 (viitetyypit): 737 uutta nimeä** — koko lista suomeksi
- UNCL4461: maksutapakoodi 51 sai nimen (aiemmin jätetty pois katkenneen lähdetekstin vuoksi)
- UBLTaxCategoryCode Z: "Nollaverokanta" → "0 % ALV"; UNCL1001 395: "Konsignaatiolasku" →
  "Kaupintamyynti" (katselmoinnin mukaisesti)
- 21 koodin nimi on tarkoituksella sama kuin englanniksi (vakiintuneet tunnukset ja erisnimet)

### Muuta

- Repositorio on nyt itsenäinen: tyylitiedostot ja englanninkieliset varakielitiedostot (SFTI 1.1.3,
  muuttamattomina) ovat mukana ja `user_config.xsl`-kieli on valmiiksi `fi`
- Työkalut lisätty: `tools/verify_fi.py` (testaus), `tools/build_fi.py` (työkirja -> XML),
  `tools/hae_peppol_esimerkit.sh`; käännöslähde kansiossa `kaannoslahteet/`
- `Headlines-BT_fi.xlsx` uusittu: sisältää nyt sekä termit että kaikki koodilistat lopullisessa
  muodossaan (aiemmin 712 termiä ilman koodilistoja)
- HTML-esimerkit generoitu uudelleen päivitetyillä kielitiedostoilla
- README päivitetty vastaamaan repositorion sisältöä; LICENSE-tiedosto lisätty (Apache 2.0)
- Todennettu: 6 näytesanomaa ja 45 OpenPEPPOLin virallista esimerkkisanomaa renderöityvät
  virheittä, fi- ja en-tulosteiden HTML-rakenne identtinen

## 4.0 (14.12.2026)

- Kielitiedostot laadittu uudelleen tyylitiedostojen version 1.1.3 (commit `8b0f417`) pohjalta;
  jokainen suomennos tarkistettu englanninkielistä lähdetekstiä vasten
- Headlines-BT: kaikki 741 merkintää; koodilistoista suomennettu noin 750 yleisintä koodia

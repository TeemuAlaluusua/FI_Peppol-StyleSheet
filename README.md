# Peppol-sanomien suomenkielinen visualisointi

Suomenkieliset kielitiedostot Peppol BIS 3 -sanomien muuntamiseen ihmisen luettavaksi
HTML-näkymäksi.

## Ongelma

Peppol-sanomat — lasku, hyvityslasku, tilaus, tilausvahvistus, lähetysilmoitus ja tuoteluettelo —
ovat rakenteista UBL-XML:ää, joka on tarkoitettu järjestelmien väliseen tiedonsiirtoon. Tieto on
elementeissä kuten `cbc:DueDate`, ja määrät, maksutavat ja ALV-luokat ovat koodeja (`C62`, `30`, `S`).
Ihminen joutuu silti lukemaan sanomia: käyttöönottotestauksessa, virheselvittelyssä ja aina kun
järjestelmä ei vielä osaa näyttää sanomaa. Tähän tarvitaan visualisointi, joka muuntaa XML:n
asiakirjan näköiseksi HTML-sivuksi koodit selitteiksi avattuina — eikä sitä ole ollut suomeksi.

## Toteutus

Visualisointi perustuu W3C:n XSLT-standardiin. XSLT-tyylitiedosto (`.xsl`) on deklaratiivinen
muunnosohjelma: mallipohjat sovitetaan XML-lähteen solmuihin XPath-lausekkeilla ja ne tuottavat
HTML:ää. Tuloste on yksi itsenäinen HTML-tiedosto.

```
Peppol-sanoma (UBL-XML)  ──►  XSLT-prosessori  ──►  HTML-sivu
                                    ▲
                     tyylitiedostot (.xsl) + kielitiedostot (.xml)
```

Pohjana ovat avoimen lähdekoodin tyylitiedostot
([bis_presentation_xslt](https://github.com/SingleFaceToIndustry/bis_presentation_xslt), Apache 2.0,
XSLT 1.0). Niissä kaikki näytettävät tekstit on eriytetty muunnoslogiikasta kielitiedostoihin, joten
uusi kieli on puhdas data-lisäys:

| Tyyppi | Sisältö | Jos käännös puuttuu |
|---|---|---|
| Otsikkotermit (`Headlines-BT_fi.xml`) | kenttien otsikot EN 16931 -tunnisteilla (`BT-9` = eräpäivä) | otsikko jää tyhjäksi |
| Koodilistat, 16 tiedostoa (esim. `UNECE_fi.xml`) | koodien selitteet (`C62` = kpl) | selite näkyy englanniksi |

Kielitiedostot on tuotettu ohjelmallisesti käännöstaulukoista tyylitiedostorepon englanninkielisiä
lähdetiedostoja vasten: rakenne seuraa lähdettä merkintä merkinnältä, joten tyylitiedostojen hakulogiikka
toimii identtisesti. Termistö on yhtenäistetty Varasto-hankkeen käännöskatselmoinnin (ammattikäännöksen
vertailu, 12/2026) mukaisesti.

## Sisältö

```
*_fi.xml                  17 kielitiedostoa: otsikkotermit (Headlines-BT) ja 16 koodilistaa
Headlines-BT_fi.xlsx      käännöstaulukot Excel-työkirjana (termit ja koodilistat)
XML-esimerkit/            kuusi keksittyä näytesanomaa, yksi jokaista sanomatyyppiä kohden
HTML-esimerkit/           näytesanomien renderöinnit: suomi, englanti ja rinnakkain
CHANGELOG_fi.md           muutosloki
```

## Käyttö

```bash
git clone https://github.com/SingleFaceToIndustry/bis_presentation_xslt.git
git clone https://github.com/TeemuAlaluusua/FI_Peppol-StyleSheet.git
```

1. Kopioi tämän repositorion 17 `*_fi.xml`-tiedostoa tyylitiedostorepon juureen muiden
   kielitiedostojen (`*_en.xml`, `*_se.xml`) viereen.
2. Vaihda kieleksi suomi tiedostossa `user_config.xsl`:

   ```xml
   <xsl:variable name="lang" select="'fi'"/>
   ```

Tyylitiedostoihin ei tarvitse koskea. Muunnos ajetaan palvelimella tai omassa sovelluksessa millä
tahansa XSLT 1.0 -prosessorilla — ei selaimessa, sillä selaimet poistavat sisäänrakennetun
XSLT-tukensa (Chrome 158, 11/2026):

```bash
xsltproc -o lasku.html ../bis_presentation_xslt/Stylesheet_BIS-Combined.xsl XML-esimerkit/lasku.xml
```

`Stylesheet_BIS-Combined.xsl` tunnistaa sanomatyypin itse; jokaiselle tyypille on myös oma
tyylitiedostonsa.

## Testaus

Julkaisu on todennettu vertaamalla suomenkielistä tulosta aina saman sanoman englanninkieliseen:

1. kaikki 17 tiedostoa ovat kelvollista UTF-8-XML:ää ilman näkymättömiä merkkejä
2. koodilistoissa on samat koodit samassa järjestyksessä kuin englanninkielisissä lähdetiedostoissa
3. otsikkotermien tunnisteet ja järjestys vastaavat englanninkielistä lähdetiedostoa
4. jokainen näytesanoma ja 45 OpenPEPPOLin virallista esimerkkisanomaa renderöityvät virheittä
   suomeksi ja englanniksi, HTML-rakenne identtisenä ja pääotsikko suomeksi

## Kattavuus ja rajoitukset

| Osa | Suomennettu |
|---|---|
| Otsikkotermit (Headlines-BT) | 741 / 741 merkintää |
| 16 koodilistaa (yksiköt, maksutavat, ALV-luokat, viitetyypit, syykoodit …) | 3 380 / 3 380 koodia¹ |

¹ 21 koodin nimi on tarkoituksella sama kuin englanniksi (vakiintuneita tunnuksia ja erisnimiä,
esim. mittayksiköiden symboleja).

- Termistö on katselmoitu Varasto-hankkeessa ammattikäännöstä (Acolad) vasten 12/2026, mutta sitä ei
  ole verrattu SFS-EN 16931-1 -standardin suomenkieliseen termistöön. Suomennokset on laadittu
  tekoälyavusteisesti suomalaisen verkkolaskukäytännön mukaan; keskeiset termit on tarkistettu
  Valtiokonttorin tietosisältövaatimuksista. Suomi.fi-sanastoissa standardin käsitteet ovat vielä
  luonnostilassa.
- Tyylitiedostoissa on kiinteitä englanninkielisiä tekstejä (alatunniste, "UBLVersion:",
  virhemerkinnät), joihin kielitiedostot eivät vaikuta, ja osa yksikkökoodeista näkyy koodina
  selitteen sijaan.
- Kielitiedostoissa on termit ja otsikot, ei termien määritelmiä tai kuvauksia.
- Näytesanomat (`XML-esimerkit/`) ovat keksittyjä renderöintitestejä varten: yritykset, tunnukset ja
  tilinumerot ovat kuvitteellisia, eikä sanomia ole validoitu Peppol-säännöillä.

**Tilanne:** versio 5.0 (21.12.2026), tehty ja testattu tyylitiedostojen versiolla 1.1.3
(commit `8b0f417`). Muutokset: [CHANGELOG_fi.md](CHANGELOG_fi.md).

## Osallistuminen

Korjaukset ja termiehdotukset ovat tervetulleita issueina. Kerro tunniste tai koodi (esim. `BT-9`
tai `UNCL4461: 30`) ja mielellään lähde, johon ehdotus perustuu. XML-tiedostot generoidaan
käännöstaulukoista, joten laajat muutokset kannattaa ehdottaa taulukkomuodossa
(`Headlines-BT_fi.xlsx`).

## Lisenssi ja lähteet

[Apache License 2.0](LICENSE), sama kuin pohjana olevissa tyylitiedostoissa, joiden
englanninkielisistä tiedostoista kielitiedostot on johdettu.

- [SFTI: bis_presentation_xslt](https://github.com/SingleFaceToIndustry/bis_presentation_xslt) (pohjana olevat tyylitiedostot)
- [OpenPEPPOL: peppol-bis-invoice-3](https://github.com/OpenPEPPOL/peppol-bis-invoice-3) ja
  [poacc-upgrade-3](https://github.com/OpenPEPPOL/poacc-upgrade-3) (viralliset esimerkkisanomat)
- [Valtiokonttori: Julkishallinnon verkkolaskujen tietosisältövaatimukset](https://cdn.valtiokonttori.fi/wordpress/uploads/sites/4/2019/08/JULKISHALLINNON-VERKKOLASKUJEN-TIETOSIS%C3%84LT%C3%96VAATIMUKSET-FI-korj-07-2019.pdf)
- [Chrome for Developers: Removing XSLT](https://developer.chrome.com/docs/web-platform/deprecating-xslt)

*In English: Finnish language files for rendering Peppol BIS 3 messages (invoice, credit note, order,
order response, despatch advice, catalogue) as human-readable HTML with the open-source presentation
stylesheets. The language layer is pure data: copy the 17 `*_fi.xml` files next to the other language
files and set `lang` to `fi` in `user_config.xsl`. Documentation in Finnish.*

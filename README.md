# Peppol-sanomien suomenkielinen visualisointi

Suomenkieliset kielitiedostot ja ylläpitotyökalut Peppol BIS 3 -sanomien muuntamiseen ihmisen
luettavaksi HTML-näkymäksi.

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

Siksi otsikkotermit on käännetty kokonaan ja koodilistoista yleisimmät koodit.

Suomennos on generoitu, ei käsin ylläpidetty: käännökset ovat TSV-taulukoissa (yksi rivi jokaista
englanninkielisen lähdetiedoston merkintää kohden), joista `build_fi.py` kirjoittaa 17 suomenkielistä
XML-tiedostoa. Rakenne seuraa lähdettä merkintä merkinnältä, ja lähteen muutokset havaitaan
vertaamalla.

```
translations/*.tsv  ──►  build_fi.py  ──►  fi/*.xml  ──►  verify_fi.py  ──►  OK / virheet
```

## Sisältö

```
fi/                        17 valmista kielitiedostoa (*_fi.xml)
translations/              käännösten lähde (TSV): muokkaa näitä, älä XML-tiedostoja
Peppol_fi_kaannokset.xlsx  samat taulukot Excel-työkirjana
tools/
  build_fi.py              taulukot + _en-lähdetiedostot -> fi/*.xml
  verify_fi.py             testausohjelma: rakenne, otsikot, renderöinti fi vs. en
  excel.py                 taulukot Exceliin ja takaisin
tests/samples/             kuusi keksittyä näytesanomaa, yksi per sanomatyyppi
CHANGELOG_fi.md            muutosloki
```

`build_fi.py` käyttää vain Pythonin standardikirjastoa; `verify_fi.py` tarvitsee `lxml`-kirjaston.

## Käyttö

```bash
git clone https://github.com/SingleFaceToIndustry/bis_presentation_xslt.git
git clone https://github.com/<omistaja>/<repositorio>.git peppol-fi
cd peppol-fi
python3 tools/build_fi.py --repo ../bis_presentation_xslt --install --set-lang
```

`--install` kopioi kielitiedostot tyylitiedostojen viereen, `--set-lang` vaihtaa kielen suomeksi
(`user_config.xsl`: `<xsl:variable name="lang" select="'fi'"/>`).

Muunnos ajetaan palvelimella tai omassa sovelluksessa millä tahansa XSLT 1.0 -prosessorilla —
ei selaimessa, sillä selaimet poistavat sisäänrakennetun XSLT-tukensa (Chrome 158, 11/2026):

```bash
xsltproc -o lasku.html ../bis_presentation_xslt/Stylesheet_BIS-Combined.xsl tests/samples/lasku.xml
```

Käännösten muuttaminen: muokkaa `translations/`-taulukoita (tai Exceliä + `excel.py tuo`), aja
`build_fi.py` ja testaa `verify_fi.py`:llä. Kun lähdetiedostot päivittyvät, `build_fi.py --check`
listaa uudet, muuttuneet ja poistuneet merkinnät.

## Testaus

`verify_fi.py` todentaa käännöksen aukkoja ja lähteestä ajautumista vastaan. Se vertaa suomenkielistä
tulosta aina saman sanoman englanninkieliseen: XML-validius, koodilistojen rakenne, otsikko jokaisella
tyylitiedostojen käyttämällä tunnisteella, ei englanniksi jääneitä termejä, ja lopuksi oikea
XSLT-renderöinti kaikilla näytesanomilla (HTML-rakenteen on oltava identtinen englannin kanssa).
Paluukoodi 0/1 sopii CI-putkeen. Versiolla 4.0 kaikki 39 OpenPEPPOLin virallista esimerkkisanomaa ja
kuusi omaa näytesanomaa muuntuivat virheittä.

## Kattavuus ja rajoitukset

| Osa | Suomennettu |
|---|---|
| Otsikkotermit (Headlines-BT) | 741 / 741 |
| 14 koodilistaa (asiakirjatyypit, ALV-luokat, maksutavat, syykoodit …) | kaikki koodit¹ |
| Yksiköt ja pakkaukset (UNECE) | 220 / 2106, yleisimmät |
| Viitetyypit (UNCL1153) | 78 / 817, yleisimmät |

¹ paitsi maksutapakoodi 51, jonka nimi on lähteessä katkennut.

- Termistöä ei ole verrattu SFS-EN 16931-1:n suomenkieliseen termistöön eikä terminologian
  asiantuntija ole tarkistanut sitä; suomennokset on laadittu tekoälyavusteisesti suomalaisen
  verkkolaskukäytännön mukaan (keskeiset termit tarkistettu Valtiokonttorin tietosisältövaatimuksista).
- Tyylitiedostoissa on kiinteitä englanninkielisiä tekstejä (alatunniste, virhemerkinnät), joihin
  kielitiedostot eivät vaikuta, ja osa yksikkökoodeista näkyy koodina selitteen sijaan.
- Näytesanomat ovat keksittyjä renderöintitestejä varten; niitä ei ole validoitu Peppol-säännöillä.

**Tilanne:** versio 4.0 (14.12.2026), tehty ja testattu tyylitiedostojen versiolla 1.1.3
(commit `8b0f417`). Muutokset: [CHANGELOG_fi.md](CHANGELOG_fi.md).

Korjaukset ja termiehdotukset ovat tervetulleita issueina ja pull requesteina: muuta
`translations/`-taulukoita, älä XML-tiedostoja, ja aja `build_fi.py` + `verify_fi.py`.

## Lisenssi ja lähteet

[Apache License 2.0](LICENSE), sama kuin pohjana olevissa tyylitiedostoissa, joiden
englanninkielisistä tiedostoista kielitiedostot on johdettu.

- [SFTI: bis_presentation_xslt](https://github.com/SingleFaceToIndustry/bis_presentation_xslt) (pohjana olevat tyylitiedostot)
- [OpenPEPPOL: peppol-bis-invoice-3](https://github.com/OpenPEPPOL/peppol-bis-invoice-3) (viralliset esimerkkisanomat)
- [Valtiokonttori: Julkishallinnon verkkolaskujen tietosisältövaatimukset](https://cdn.valtiokonttori.fi/wordpress/uploads/sites/4/2019/08/JULKISHALLINNON-VERKKOLASKUJEN-TIETOSIS%C3%84LT%C3%96VAATIMUKSET-FI-korj-07-2019.pdf)
- [Chrome for Developers: Removing XSLT](https://developer.chrome.com/docs/web-platform/deprecating-xslt)

*In English: Finnish language files and tooling for rendering Peppol BIS 3 messages as human-readable
HTML with the open-source presentation stylesheets. The language layer is pure data: copy the 17 files
in `fi/` next to the other language files and set `lang` to `fi`. Documentation in Finnish.*












===============================

# Peppol-sanomien suomenkielinen visualisointi

Suomenkieliset kielitiedostot ja ylläpitotyökalut Peppol BIS 3 -sanomien muuntamiseen ihmisen luettavaksi HTML-näkymäksi.

Ongelma

Peppol-verkossa liikkuvat sanomat — lasku, hyvityslasku, tilaus, tilausvahvistus, lähetysilmoitus ja tuoteluettelo — ovat rakenteista UBL-XML:ää. Ne on tarkoitettu järjestelmien väliseen tiedonsiirtoon, ei ihmisen luettavaksi: tieto on elementeissä kuten cbc:DueDate ja cac:TaxTotal, määrät ja summat koodattuina (yksikkö C62, maksutapa 30, ALV-luokka S). Sanoman sisällön tarkistaminen suoraan XML:stä vaatii sekä XML-osaamista että EN 16931 -tietomallin ja UN/CEFACT-koodilistojen tuntemusta.

Käytännössä ihminen joutuu kuitenkin lukemaan sanomia: käyttöönottotestauksessa, virhetilanteiden selvittelyssä, kirjanpidon tarkastuksessa ja aina kun vastaanottava järjestelmä ei vielä osaa näyttää sanomaa. Tähän tarvitaan visualisointi: muunnos, joka tuottaa XML:stä selkokielisen asiakirjan näköisen HTML-sivun — otsikot, osapuolet, rivit ja summat taulukkoina, koodit selitteiksi avattuina.

Avoimia visualisointipohjia on olemassa, mutta ei suomeksi. Ilman suomenkielistä näkymää lasku näkyy suomalaiselle käyttäjälle englanniksi ("Due date", "Allowance") tai raakana XML:nä. Tämä repositorio täyttää sen aukon: se tuottaa ja ylläpitää suomenkielisen kieliversion olemassa olevaan avoimen lähdekoodin pohjaan ja sisältää testausohjelman, jolla käännöksen kattavuus ja renderöityvyys todennetaan automaattisesti.


# Peppol-StyleSheet-suomennos-ja-testaustyökalu

Suomenkieliset kielitiedostot SFTI:n (Single Face To Industry) bis_presentation_xslt-tyylitiedostoihin sekä työkalut käännösten ylläpitoon ja testaukseen.

SFTI:n tyylitiedostot (XSLT) muuntavat Peppol BIS 3 -sanoman XML:stä ihmisen luettavaksi HTML-sivuksi. Alkuperäisessä repossa kielinä ovat englanti, ruotsi ja puola. Tämän repositorion 17 kielitiedostolla sama näkymä saadaan suomeksi. Kenttien otsikot ja koodien selitteet tulevat kielitiedostoista, joten itse tyylitiedostoihin (*.xsl) ei tarvitse koskea.

Luettava suomenkielinen näkymä helpottaa sanomien käyttöönottoa, testausta ja virhetilanteiden selvittämistä, kun XML:ää ei tarvitse lukea sellaisenaan.

## Tunnetut rajoitukset
* Termistöä ei ole verrattu SFS-EN 16931-1 -standardin suomenkieliseen termistöön, eikä terminologian asiantuntija ole vielä tarkistanut sitä. Suomennokset on laadittu tekoälyavusteisesti. Termit noudattavat suomalaista verkkolaskukäytäntöä, ja keskeiset on tarkistettu Valtiokonttorin julkishallinnon tietosisältövaatimuksista (esim. maksuviite, tiliöintiviite). Suomi.fi-sanastoissa standardin käsitteet ovat vielä luonnostilassa.
* Tyylitiedostossa on kiinteitä englanninkielisiä tekstejä, joihin kielitiedostot eivät vaikuta: alatunnisteen tekstit, "UBLVersion:", "% of" alennuksen laskentaperusteessa, "[ver. …]", "[Name: …]" sekä virhemerkinnät kuten "[No unit code]". Myös verojärjestelmän tunnus "VAT" tulee sellaisenaan sanomasta.
* Kuvaustekstit puuttuvat. Kielitiedostoissa on termit ja otsikot, ei termien määritelmiä tai kuvauksia.
Näytesanomat (tests/samples/) ovat keksittyjä renderöintitestejä varten. Yritykset, tunnukset ja tilinumerot ovat kuvitteellisia, sanomia ei ole validoitu Peppol-säännöillä, eikä niitä ole tarkoitettu sanomien malliksi.

## Osallistuminen

Korjaukset ja termiehdotukset ovat tervetulleita.

Ilmoita virheellisestä tai kömpelöstä suomennoksesta issuena. Kerro tunniste tai koodi (esim. BT-9 tai UNCL4461: 30) ja mielellään lähde, johon ehdotus perustuu.

## Lisenssi
Apache License 2.0, sama kuin SFTI:n repossa. Kielitiedostot on johdettu repon englanninkielisistä tiedostoista: rakenne, koodit ja suomentamatta jääneet koodinimet ovat niistä sellaisenaan.

## Lähteet: 
* https://github.com/SingleFaceToIndustry/bis_presentation_xslt

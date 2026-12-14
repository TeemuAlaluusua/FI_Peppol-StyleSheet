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

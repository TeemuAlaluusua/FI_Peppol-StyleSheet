#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Suomenkielisten kielitiedostojen testausohjelma.

Vertaa suomenkielistä tulosta aina saman sanoman englanninkieliseen:

  1. kaikki *_fi.xml-tiedostot ovat kelvollista UTF-8-XML:ää ilman näkymättömiä merkkejä
  2. koodilistoissa on samat koodit samassa järjestyksessä kuin *_en.xml-tiedostoissa
     (UBLInvoiceBaseType saa lisäksi sisältää dokumentoidut lisärivit)
  3. otsikkotermien tunnisteet ja järjestys vastaavat Headlines-BT_en.xml-tiedostoa
     (lisäksi sallitaan tir01-p45 kuten ruotsinkielisessä tiedostossa)
  4. jokainen näytesanoma renderöityy suomeksi ja englanniksi: HTML-rakenne identtinen,
     pääotsikko suomeksi, eikä tunnettuja englanninkielisiä otsikoita jää näkyviin

Käyttö:
  python3 tools/verify_fi.py                          # repo = tämän tiedoston yläkansio
  python3 tools/verify_fi.py --samples tests/peppol-esimerkit
  python3 tools/verify_fi.py --html-out HTML-esimerkit   # kirjoittaa fi/en/rinnakkain/index
  python3 tools/verify_fi.py --no-render

Paluukoodi 0 = ei virheitä, 1 = virheitä; sopii CI-putkeen. Vaatii lxml-kirjaston.
Ohjelma ei muuta repoa: renderöinti tehdään väliaikaisissa kopioissa.
"""
import argparse
import glob
import os
import re
import shutil
import sys
import tempfile
import unicodedata

from lxml import etree

BAD_CHARS = ['\u00ad', '\u200b', '\u200c', '\u200d', '\ufeff', '\u2028']
BASETYPE_EXTRAS = {'Order', 'OrderResponse', 'DespatchAdvice', 'Catalogue'}
HEADLINES_EXTRAS = {'tir01-p45'}
ROOT_STYLESHEET = {
    'Invoice': 'Stylesheet_BIS-BILLING-3_Invoice+CreditNote.xsl',
    'CreditNote': 'Stylesheet_BIS-BILLING-3_Invoice+CreditNote.xsl',
    'Order': 'Stylesheet_BIS-Order.xsl',
    'OrderResponse': 'Stylesheet_BIS-OrderResponse.xsl',
    'DespatchAdvice': 'Stylesheet_BIS-DespatchAdvice.xsl',
    'Catalogue': 'Stylesheet_BIS-Catalogue.xsl',
}
# englanninkielisiä otsikoita, joita ei saa näkyä suomenkielisessä tulosteessa
EN_LEAKS = ['Due date', 'Invoice number', 'Payment means', 'Document type',
            'Delivery date', 'Buyer reference', 'Allowance', 'Item name',
            'Requested delivery', 'Despatch advice number', 'Order number',
            'Catalogue number', 'VAT category code']

RINNAKKAIN = ('<!DOCTYPE html><html lang="fi"><head><meta charset="utf-8">'
              '<title>{name} – fi / en</title><style>body{{margin:0;display:flex;'
              'height:100vh}}iframe{{flex:1;border:0;border-right:1px solid #999}}'
              '</style></head><body><iframe src="{name}.fi.html"></iframe>'
              '<iframe src="{name}.en.html"></iframe></body></html>')


def codes(path):
    tree = etree.parse(path)
    return [(r.xpath('./*[local-name()="Value"]/*[local-name()="SimpleValue"]')[0].text or '').strip()
            for r in tree.xpath('//*[local-name()="Row"]')]


def headline_ids(path):
    return [b.get('id') or '' for b in
            etree.parse(path).xpath('//*[local-name()="BusinessTerm"]')]


def make_env(repo, lang):
    """Kopioi tyylitiedostot ja kielitiedostot väliaikaiskansioon ja asettaa kielen."""
    d = tempfile.mkdtemp(prefix='verify_%s_' % lang)
    for f in glob.glob(os.path.join(repo, '*.xsl')) + glob.glob(os.path.join(repo, '*.xml')):
        shutil.copy(f, d)
    cfg = os.path.join(d, 'user_config.xsl')
    s = open(cfg, encoding='utf-8').read()
    s = re.sub(r'(name="lang"\s+select=)"\'[^\']*\'"', '\\1"\'%s\'"' % lang, s)
    open(cfg, 'w', encoding='utf-8').write(s)
    return d


def tag_sequence(html):
    return re.findall(r'<([a-zA-Z0-9]+)', html)


def visible_text(html):
    body = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.S)
    return ' | '.join(re.findall(r'>([^<>]+)<', body))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    default_repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument('--repo', default=default_repo,
                    help='kansio, jossa tyylitiedostot ja kielitiedostot ovat (oletus: repon juuri)')
    ap.add_argument('--samples', default=None,
                    help='näytesanomien kansio (oletus: <repo>/XML-esimerkit)')
    ap.add_argument('--html-out', default=None,
                    help='kirjoita renderöinnit tähän kansioon (fi, en, rinnakkain, index)')
    ap.add_argument('--no-render', action='store_true', help='ohita renderöintitestit')
    args = ap.parse_args()
    repo = os.path.abspath(args.repo)
    samples_dir = os.path.abspath(args.samples or os.path.join(repo, 'XML-esimerkit'))
    errors, warnings = [], []

    # 1–3: tiedostot ja rakenne
    fi_files = sorted(glob.glob(os.path.join(repo, '*_fi.xml')))
    if not fi_files:
        sys.exit('Ei *_fi.xml-tiedostoja kansiossa %s' % repo)
    for f in fi_files:
        base = os.path.basename(f)
        raw = open(f, 'rb').read()
        if raw.startswith(b'\xef\xbb\xbf'):
            errors.append(base + ': BOM')
        if b'\r' in raw:
            errors.append(base + ': CR-rivinvaihto')
        text = raw.decode('utf-8')
        if unicodedata.normalize('NFC', text) != text:
            errors.append(base + ': teksti ei ole NFC-muodossa')
        for ch in BAD_CHARS:
            if ch in text:
                errors.append('%s: näkymätön merkki U+%04X' % (base, ord(ch)))
        try:
            etree.parse(f)
        except etree.XMLSyntaxError as e:
            errors.append('%s: %s' % (base, e))
            continue
        en = os.path.join(repo, base.replace('_fi.xml', '_en.xml'))
        if not os.path.exists(en):
            warnings.append(base + ': _en-vastine puuttuu, rakennevertailu ohitettu')
            continue
        if base == 'Headlines-BT_fi.xml':
            fi_ids = [i for i in headline_ids(f) if i not in HEADLINES_EXTRAS]
            if fi_ids != headline_ids(en):
                errors.append(base + ': tunnisteet tai järjestys poikkeavat en-tiedostosta')
        else:
            cf, ce = codes(f), codes(en)
            if base == 'UBLInvoiceBaseType_fi.xml':
                if cf[:len(ce)] != ce or set(cf[len(ce):]) - BASETYPE_EXTRAS:
                    errors.append(base + ': rakenne ei ole en + dokumentoidut lisärivit')
            elif cf != ce:
                errors.append(base + ': koodit tai järjestys poikkeavat en-tiedostosta')
    print('Tiedostot ja rakenne: %s' % ('OK (%d tiedostoa)' % len(fi_files) if not errors else 'VIRHEITÄ'))

    # 4: renderöinti
    if not args.no_render:
        samples = sorted(glob.glob(os.path.join(samples_dir, '**', '*.xml'), recursive=True))
        if not samples:
            errors.append('Ei näytesanomia kansiossa %s' % samples_dir)
        env_fi, env_en = make_env(repo, 'fi'), make_env(repo, 'en')
        titles = dict(zip(codes(os.path.join(repo, 'UBLInvoiceBaseType_en.xml')) + sorted(BASETYPE_EXTRAS),
                          []))  # ei käytetä; otsikot haetaan fi-tiedostosta alla
        fi_bt = etree.parse(os.path.join(repo, 'UBLInvoiceBaseType_fi.xml'))
        fi_titles = {}
        for r in fi_bt.xpath('//*[local-name()="Row"]'):
            v = r.xpath('./*[local-name()="Value"]/*[local-name()="SimpleValue"]')
            if len(v) > 1:
                fi_titles[(v[0].text or '').strip()] = (v[1].text or '').strip()
        cache = {}

        def transform(env, ss, xml):
            key = (env, ss)
            if key not in cache:
                cache[key] = etree.XSLT(etree.parse(os.path.join(env, ss)))
            return str(cache[key](etree.parse(xml)))

        rendered = skipped = 0
        outputs = {}
        for sample in samples:
            name = os.path.splitext(os.path.basename(sample))[0]
            try:
                root = etree.QName(etree.parse(sample).getroot()).localname
            except etree.XMLSyntaxError:
                warnings.append(name + ': ei jäsenny, ohitettu')
                continue
            ss = ROOT_STYLESHEET.get(root)
            if ss is None:
                skipped += 1
                continue
            try:
                html_fi = transform(env_fi, ss, sample)
                html_en = transform(env_en, ss, sample)
            except etree.XSLTApplyError as e:
                errors.append('%s: muunnos epäonnistui: %s' % (name, e))
                continue
            rendered += 1
            outputs[name] = (root, html_fi, html_en)
            if tag_sequence(html_fi) != tag_sequence(html_en):
                errors.append(name + ': HTML-rakenne eroaa englanninkielisestä')
            if len(html_fi) < 2000:
                errors.append(name + ': tulos epäilyttävän lyhyt')
            expected = fi_titles.get(root)
            h2 = re.findall(r'<h2[^>]*>\s*([^<]*)', html_fi)
            if expected and not any(expected in x for x in h2):
                errors.append('%s: pääotsikko ei ole "%s"' % (name, expected))
            texts = visible_text(html_fi)
            for leak in EN_LEAKS:
                if re.search(r'\b' + re.escape(leak) + r'\b', texts):
                    warnings.append('%s: englanninkielinen otsikko näkyvissä: %r' % (name, leak))
        print('Renderöinti: %d sanomaa, %d ohitettu (ei tyylitiedostoa)%s'
              % (rendered, skipped, '' if not errors else ' — VIRHEITÄ'))

        if args.html_out and outputs:
            out = os.path.abspath(args.html_out)
            os.makedirs(out, exist_ok=True)
            items = []
            for name in sorted(outputs):
                root, html_fi, html_en = outputs[name]
                for suffix, html in (('fi', html_fi), ('en', html_en)):
                    open(os.path.join(out, '%s.%s.html' % (name, suffix)),
                         'w', encoding='utf-8', newline='\n').write(html)
                open(os.path.join(out, '%s.rinnakkain.html' % name),
                     'w', encoding='utf-8', newline='\n').write(RINNAKKAIN.format(name=name))
                items.append('<li>%s (%s): <a href="%s.fi.html">suomi</a> · '
                             '<a href="%s.en.html">englanti</a> · '
                             '<a href="%s.rinnakkain.html">rinnakkain</a></li>'
                             % (name, root, name, name, name))
            index = ('<!DOCTYPE html><html lang="fi"><head><meta charset="utf-8">'
                     '<title>Renderöinnit fi / en</title></head><body><h1>Renderöinnit</h1>'
                     '<ul>%s</ul></body></html>' % ''.join(items))
            open(os.path.join(out, 'index.html'), 'w', encoding='utf-8', newline='\n').write(index)
            print('Renderöinnit kirjoitettu: %s' % out)
        shutil.rmtree(env_fi, ignore_errors=True)
        shutil.rmtree(env_en, ignore_errors=True)

    for w in warnings:
        print('VAROITUS:', w)
    for e in errors:
        print('VIRHE:', e)
    print('YHTEENVETO: %s' % ('kaikki kunnossa' if not errors else '%d virhettä' % len(errors)))
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()

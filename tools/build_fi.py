#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Päivittää *_fi.xml-kielitiedostot käännöstyökirjasta.

Lähde on katselmointityökirja (kaannoslahteet/*.xlsx), jossa on välilehdet
"Termit" ja "SFTI-koodilistat". Jokaiselle merkinnälle valitaan arvo näin:

  1. katselmoinnin ehdotus ("FI: soveltuvampi termi ehdotus" / "FI: vaihtoehtoinen nimi")
  2. muuten Acoladin termi, paitsi jos Selite-sarake toteaa sen virheelliseksi,
     harhaanjohtavaksi tai väärälle termille käännetyksi
  3. muuten tiedoston nykyinen arvo

Monivaihtoehtoinen ehdotus (";" tai rivinvaihto): nykyinen arvo säilyy, jos se on
vaihtoehtojen joukossa; muuten otetaan ensimmäinen. "????" = ei ehdotusta.
Pelkkä kirjainkokoero ei muuta nykyistä arvoa. "(ei otsikkoa)" = tyhjä DisplayName.

Käyttö:
  python3 tools/build_fi.py                       # työkirja: kaannoslahteet/ uusin .xlsx
  python3 tools/build_fi.py --workbook polku.xlsx --repo .

Ohjelma muokkaa *_fi.xml-tiedostoja paikallaan ja tulostaa muutosraportin.
Rakennetta (merkintöjen määrää tai järjestystä) se ei muuta: uudet merkinnät
lisätään käsin *_en.xml-tiedoston mukaisesti ennen ajoa. Aja lopuksi
tools/verify_fi.py. Vaatii lxml- ja openpyxl-kirjastot.
"""
import argparse
import collections
import glob
import os
import re
import sys

from lxml import etree
from openpyxl import load_workbook

DECL = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
TERM_FLAG = re.compile(r'Acoladin (termi:|rivi on käännetty)', re.I)
CODE_FLAG = re.compile(r'Acoladin nimi:', re.I)
EMPTY_TAGS = ('Version', 'CanonicalUri', 'CanonicalVersionUri', 'SimpleValue', 'DisplayName')


def clean(v):
    return v.strip() if isinstance(v, str) else ('' if v is None else str(v))


def keep_case(new, current):
    if new and current and new != current and new.casefold() == current.casefold():
        return current
    return new


def pick_proposal(proposal, current):
    proposal = clean(proposal)
    if not proposal or '???' in proposal:
        return None
    parts = [p.strip() for p in re.split(r'[;\n]+', proposal) if p.strip()]
    if not parts:
        return None
    return current if current in parts else parts[0]


def final_term(row, current):
    acolad, note = clean(row[10]), clean(row[14])
    proposal = pick_proposal(row[12], current)
    if proposal:
        return keep_case(proposal, current)
    if acolad and not TERM_FLAG.search(note):
        return keep_case(acolad, current)
    return current


def final_display(row, current):
    """current: None = ei elementtiä, '' = tyhjä elementti, muu = teksti."""
    acolad_dn, alt_dn, note = clean(row[11]), clean(row[13]), clean(row[14])
    candidate = alt_dn or (acolad_dn if acolad_dn and not TERM_FLAG.search(note) else '')
    if not candidate:
        return current
    if candidate == '(ei otsikkoa)':
        return ''
    return keep_case(candidate, current or '')


def write_matching_style(path, original_text, tree):
    """Kirjoittaa puun säilyttäen tiedoston oman tyhjien elementtien muodon."""
    body = DECL + etree.tostring(tree.getroot(), encoding='unicode') + '\n'
    for tag in EMPTY_TAGS:
        long_form, short_form = '<%s></%s>' % (tag, tag), '<%s/>' % tag
        if long_form in original_text and short_form not in original_text:
            body = body.replace(short_form, long_form)
        elif short_form in original_text and long_form not in original_text:
            body = body.replace(long_form, short_form)
    open(path, 'w', encoding='utf-8', newline='\n').write(body)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    default_repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument('--repo', default=default_repo)
    ap.add_argument('--workbook', default=None,
                    help='käännöstyökirja (oletus: uusin kaannoslahteet/*.xlsx)')
    args = ap.parse_args()
    repo = os.path.abspath(args.repo)
    workbook = args.workbook or max(
        glob.glob(os.path.join(repo, 'kaannoslahteet', '*.xlsx')), default=None)
    if not workbook:
        sys.exit('Käännöstyökirjaa ei löydy: anna --workbook')
    print('Työkirja:', workbook)

    wb = load_workbook(workbook, read_only=True, data_only=True)
    term_rows = [r for r in list(wb['Termit'].iter_rows(values_only=True))[1:]
                 if any(v is not None for v in r)]
    code_rows = [r for r in list(wb['SFTI-koodilistat'].iter_rows(values_only=True))[1:]
                 if any(v is not None for v in r)]

    by_pair, by_id, noid_by_term = {}, collections.defaultdict(list), {}
    for r in term_rows:
        rid, en = clean(r[1]), clean(r[4])
        by_pair.setdefault((rid, en), r)
        by_id[rid].append(r)
        if clean(r[2]) == '(ei tunnistetta)':
            noid_by_term[en] = r

    # Headlines: en-termi haetaan _en-tiedostosta samasta kohdasta
    en_path = os.path.join(repo, 'Headlines-BT_en.xml')
    en_entries = []
    for b in etree.parse(en_path).xpath('//*[local-name()="BusinessTerm"]'):
        tn = b.xpath('./*[local-name()="TermName"]')
        en_entries.append((b.get('id') or '',
                           clean(tn[0].text) if tn and tn[0].text else ''))
    en_ids = {i for i, _ in en_entries}

    fi_path = os.path.join(repo, 'Headlines-BT_fi.xml')
    original = open(fi_path, encoding='utf-8').read()
    tree = etree.parse(fi_path)
    fi_terms = tree.xpath('//*[local-name()="BusinessTerm"]')
    term_changes, dn_changes, unmatched = [], [], []
    pos = 0
    for b in fi_terms:
        bid = b.get('id') or ''
        if bid and bid not in en_ids:
            continue  # vain suomessa oleva lisämerkintä (esim. tir01-p45)
        en_id, en_term = en_entries[pos]
        pos += 1
        if bid != en_id:
            sys.exit('Headlines ei ole linjassa en-tiedoston kanssa: %r vs %r' % (bid, en_id))
        row = by_pair.get((en_id, en_term))
        if row is None and en_id and len(by_id.get(en_id, [])) == 1:
            row = by_id[en_id][0]
        if row is None and not en_id:
            row = noid_by_term.get(en_term)
        if row is None:
            if en_term:
                unmatched.append((en_id, en_term))
            continue
        tn = b.xpath('./*[local-name()="TermName"]')[0]
        current = clean(tn.text)
        new = final_term(row, current)
        if new != current:
            term_changes.append((en_id or '(tyhjä)', current, new))
            tn.text = new
        dn_el = b.xpath('./*[local-name()="DisplayName"]')
        current_dn = (clean(dn_el[0].text) if dn_el[0].text else '') if dn_el else None
        new_dn = final_display(row, current_dn)
        if new_dn != current_dn:
            dn_changes.append((en_id or '(tyhjä)', current_dn, new_dn))
            if dn_el:
                dn_el[0].text = new_dn or None
            else:
                el = etree.SubElement(b, b.tag.replace('BusinessTerm', 'DisplayName'))
                el.text = new_dn or None
                tn.tail, el.tail = '\n\t\t', '\n\t'
    if term_changes or dn_changes:
        write_matching_style(fi_path, original, tree)
    print('Headlines-BT: %d termimuutosta, %d lyhytotsikkomuutosta, %d ilman työkirjariviä'
          % (len(term_changes), len(dn_changes), len(unmatched)))
    for i, old, new in term_changes:
        print('  %-24s %s -> %s' % (i, old, new))
    for i, old, new in dn_changes:
        print('  %-24s %r -> %r' % (i, old, new))
    for u in unmatched:
        print('  EI TYÖKIRJASSA:', u)

    # Koodilistat
    code_index = {(clean(r[1]), clean(r[3])): r for r in code_rows}
    total = collections.Counter()
    for f in sorted(glob.glob(os.path.join(repo, '*_fi.xml'))):
        base = os.path.basename(f)[:-len('_fi.xml')]
        if base == 'Headlines-BT':
            continue
        original = open(f, encoding='utf-8').read()
        tree = etree.parse(f)
        changed = False
        for row_el in tree.xpath('//*[local-name()="Row"]'):
            values = row_el.xpath('./*[local-name()="Value"]/*[local-name()="SimpleValue"]')
            if len(values) < 2:
                continue
            code = clean(values[0].text)
            current = clean(values[1].text)
            r = code_index.get((base, code))
            if r is None:
                continue
            acolad, alt, note = clean(r[6]), clean(r[7]), clean(r[8])
            new = alt or (acolad if acolad and not CODE_FLAG.search(note) else current)
            new = keep_case(new, current)
            if new and new != current:
                values[1].text = new
                total[base] += 1
                changed = True
        if changed:
            write_matching_style(f, original, tree)
    print('Koodilistat: %d muutosta' % sum(total.values()))
    for base, n in sorted(total.items()):
        print('  %-36s %d' % (base, n))


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Collega le pagine di livello alle pagine sulle regole dello stesso CCNL (prova, ferie,
preavviso, comporto) e completa i link dalle pagine indice. Blocco tra <!--rg--> e <!--/rg-->,
idempotente: si può rilanciare dopo ogni rigenerazione. Aggiorna lastmod in sitemap.
Uso: python3 scripts/link_regole.py"""
import datetime as dt
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OGGI = dt.date.today().isoformat()
REGOLE = [("periodo-di-prova", "Periodo di prova"), ("ferie-permessi", "Ferie e permessi"),
          ("preavviso", "Preavviso"), ("comporto-malattia", "Comporto malattia")]
TITOLO_HUB = {"periodo-di-prova": "Periodo di prova", "ferie-permessi": "Ferie e permessi",
              "preavviso": "Preavviso", "comporto-malattia": "Comporto per malattia"}
toccate = []

for ccnl in sorted((ROOT / "stipendio-netto").iterdir()):
    if not ccnl.is_dir():
        continue
    presenti = [(s, n) for s, n in REGOLE if (ccnl / s / "index.html").exists()]
    if not presenti:
        continue
    base = f"/stipendio-netto/{ccnl.name}/"
    regole = {s for s, _ in REGOLE}
    for pag in sorted(ccnl.glob("*/index.html")):
        if pag.parent.name in regole:
            continue
        t = pag.read_text(encoding="utf-8")
        m = re.search(r"<h2>Altri livelli (.+?)</h2>", t)
        if not m:
            continue
        sigla = m.group(1)
        li = "".join(f'<li><a href="{base}{s}/">{n}</a></li>' for s, n in presenti)
        blocco = f'<!--rg--><h2>Regole del CCNL {sigla}</h2><ul class="lv">{li}</ul><!--/rg-->'
        nuovo = re.sub(r"<!--rg-->.*?<!--/rg-->", "", t, flags=re.S)
        nuovo = nuovo.replace(m.group(0), blocco + m.group(0), 1)
        if nuovo != t:
            pag.write_text(nuovo, encoding="utf-8")
            toccate.append(pag)
    hub = ccnl / "index.html"
    t = hub.read_text(encoding="utf-8")
    mt = re.search(r"<title>(?:Stipendio netto )?(?:CCNL )?(.+?) 2026", t)
    nome = mt.group(1) if mt else ccnl.name
    mancanti = [s for s, _ in presenti if f'href="{base}{s}/"' not in t]
    if mancanti and '<h2 id="altri-ccnl">' in t:
        agg = "".join(f'<p><a href="{base}{s}/">{TITOLO_HUB[s]} nel CCNL {nome}</a></p>' for s in mancanti)
        hub.write_text(t.replace('<h2 id="altri-ccnl">', agg + '<h2 id="altri-ccnl">', 1), encoding="utf-8")
        toccate.append(hub)

sm = ROOT / "sitemap.xml"
s = sm.read_text(encoding="utf-8")
for p in toccate:
    url = "https://stipendioccnl.it/" + str(p.parent.relative_to(ROOT)) + "/"
    s = re.sub(rf"(<loc>{re.escape(url)}</loc><lastmod>)[^<]*", rf"\g<1>{OGGI}", s)
sm.write_text(s, encoding="utf-8")
print(len(toccate), "pagine")
for p in toccate:
    print(" ", p.parent.relative_to(ROOT))

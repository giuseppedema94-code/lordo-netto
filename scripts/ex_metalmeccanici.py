#!/usr/bin/env python3
"""Pagine livello Metalmeccanici: aggiunge il vecchio livello (pre riforma 2021, tabella FIM-CISL giugno 2024) a title, description e H1,
perché su Google si cerca ancora "metalmeccanico 5 livello". Si può rilanciare: salta le pagine già aggiornate.
Uso: python3 scripts/ex_metalmeccanici.py"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EX = {"d1": "1°-2°", "d2": "3°", "c1": "3° super", "c2": "4°", "c3": "5°", "b1": "5° super", "b2": "6°", "b3": "7°", "a1": "8°"}

for liv, ex in EX.items():
    f = ROOT / f"stipendio-netto/metalmeccanici/{liv}-livello/index.html"
    s = f.read_text(encoding="utf-8")
    if "(ex " in s[:600]:
        continue
    L = liv.upper()
    netto = re.search(r"<title>.*?: ([\d.,]+) €</title>", s).group(1)
    tit = html.escape(f"Stipendio metalmeccanico {L} (ex {ex} livello): {netto} € netti", quote=True)
    s = re.sub(r"<title>.*?</title>", f"<title>{tit}</title>", s, count=1)
    for k in ('property="og:title"', 'name="twitter:title"'):
        s = re.sub(rf'<meta {k} content="[^"]*">', f'<meta {k} content="{tit}">', s, count=1)
    for k in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        s = re.sub(rf'(<meta {k} content="CCNL Metalmeccanici, livello {L})(:)', rf"\1 (ex {ex} livello)\2", s, count=1)
    s = s.replace(f"<h1>Stipendio netto Metalmeccanici livello {L} 2026", f"<h1>Stipendio netto Metalmeccanici livello {L} (ex {ex}) 2026", 1)
    f.write_text(s, encoding="utf-8")
    print(liv, html.unescape(tit), len(html.unescape(tit)))

#!/usr/bin/env python3
"""Accorcia title (<=60) e description (<=160) delle pagine livello già pubblicate,
con le stesse regole di genera_ccnl.py. Si può rilanciare: non cambia le pagine già corte.
Uso: python3 scripts/meta_livelli.py"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from genera_ccnl import titolo_corto  # noqa: E402

PAT = re.compile(r"^(CCNL .+?, .+?: minimo [\d.,]+ €) lordi al mese a tempo pieno: retribuzione netta di circa ([\d.,]+ €) "
                 r"in busta nel 2026\. Netto annuo, tredicesima e calcolo con IRPEF e INPS\.$")
TIT = re.compile(r"^Stipendio netto CCNL .+ 2026: [\d.,]+ €$")
cambiate = []
for f in sorted(ROOT.glob("stipendio-netto/*/*/index.html")):
    s = o = f.read_text(encoding="utf-8")
    t = html.unescape(re.search(r"<title>(.*?)</title>", s).group(1))
    if TIT.match(t) and len(t) > 60:
        n = html.escape(titolo_corto(t), quote=True)
        s = re.sub(r"<title>.*?</title>", f"<title>{n}</title>", s, count=1)
        for k in ('property="og:title"', 'name="twitter:title"'):
            s = re.sub(rf'<meta {k} content="[^"]*">', f'<meta {k} content="{n}">', s, count=1)
    m = re.search(r'<meta name="description" content="([^"]*)">', s)
    g = PAT.match(html.unescape(m.group(1)))
    if g:
        n = html.escape(f"{g[1]} lordi, circa {g[2]} netti al mese nel 2026. Netto annuo, tredicesima, IRPEF e INPS.", quote=True)
        for k in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
            s = re.sub(rf'<meta {k} content="[^"]*">', f'<meta {k} content="{n}">', s, count=1)
    if s != o:
        f.write_text(s, encoding="utf-8")
        cambiate.append(str(f.parent.relative_to(ROOT)))
print(len(cambiate), "pagine aggiornate")
print("\n".join(cambiate), file=sys.stderr)

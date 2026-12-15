#!/usr/bin/env python3
"""Aggiunge alle pagine livello un testo proprio: chi rientra nel livello, profili, scatti,
confronto con i livelli vicini (calcolato dai minimi delle pagine sorelle) e FAQ specifiche.
I testi stanno in data/livelli-testi.json; il blocco è tra <!--tl--> e <!--/tl-->, quindi
si può rilanciare dopo ogni rigenerazione. Nessuna AI: template + dati verificati.
Uso: python3 scripts/testi_livelli.py"""
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OGGI = dt.date.today().isoformat()
LEAD = re.compile(r'<p class="lead">.*?, al (.+?) la retribuzione minima è di ([\d.]+,\d\d) € lordi al mese per ([\d,]+) mensilità')
E = lambda s: html.escape(s, quote=False)


def num(s):
    return float(s.replace(".", "").replace(",", "."))


def eur(v):
    return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fratelli(cartella):
    out = []
    for p in sorted(cartella.glob("*/index.html")):
        m = LEAD.search(p.read_text(encoding="utf-8"))
        if m:
            out.append((num(m[2]), m[1], p.parent.name, float(m[3].replace(",", "."))))
    return sorted(out)


def confronto(rel, sigla):
    """Frase sui livelli vicini, dai minimi pubblicati nelle pagine dello stesso CCNL."""
    cart = (ROOT / rel).parent
    liv = fratelli(cart)
    i = next((k for k, x in enumerate(liv) if x[2] == (ROOT / rel).name), None)
    if i is None or len(liv) < 2:
        return ""
    v, nome, _, mens = liv[i]
    pezzi = []
    if i > 0:
        g, n, s, _ = liv[i - 1]
        pezzi.append(f'rispetto al <a href="/{cart.relative_to(ROOT)}/{s}/">{E(n)}</a> il minimo è più alto di {eur(v - g)} € lordi al mese '
                     f'({eur((v - g) * mens)} € l\'anno)')
    if i < len(liv) - 1:
        g, n, s, _ = liv[i + 1]
        pezzi.append(f'per passare al <a href="/{cart.relative_to(ROOT)}/{s}/">{E(n)}</a> servono {eur(g - v)} € lordi in più al mese')
    return (f"<p>Nella scala del CCNL {E(sigla)}, " + "; ".join(pezzi) + ". Sono differenze tra minimi: "
            "superminimi e scatti di anzianità restano a parte.</p>")


def blocco(rel, t):
    h = [f'<!--tl--><h2>{E(t["titolo"])}</h2>']
    h += [f"<p>{p}</p>" for p in t["paragrafi"]]
    if t.get("profili"):
        h.append(f'<p>{E(t.get("profili_intro", "Esempi di profili inquadrati in questo livello secondo il contratto:"))}</p>'
                 '<ul>' + "".join(f"<li>{E(x)}</li>" for x in t["profili"]) + "</ul>")
    c = confronto(rel, t["sigla"]) if t.get("confronto", True) else ""
    if c:
        h.append("<h3>Differenza con i livelli vicini</h3>" + c)
    if t.get("fonte"):
        h.append(f'<p class="note">Fonte: <a href="{html.escape(t["fonte"]["url"])}" rel="noopener" target="_blank">{E(t["fonte"]["testo"])}</a>.</p>')
    return "".join(h) + "<!--/tl-->\n"


def applica(rel, t):
    f = ROOT / rel / "index.html"
    s = o = f.read_text(encoding="utf-8")
    s = re.sub(r"<!--tl-->.*?<!--/tl-->\n?", "", s, flags=re.S)
    s = re.sub(r"<!--tlf-->.*?<!--/tlf-->", "", s, flags=re.S)
    ins = blocco(rel, t)
    k = s.find("<h2>Lordo e netto per mese")
    if k < 0:
        k = s.find("<h2>Dal lordo al netto")
    if k < 0:
        sys.exit(f"{rel}: punto di inserimento non trovato")
    s = s[:k] + ins + s[k:]
    faq = t.get("faq", [])
    if faq:
        tag = "<h2>Domande frequenti</h2>"
        if tag not in s:
            sys.exit(f"{rel}: sezione FAQ non trovata")
        s = s.replace(tag, tag + "<!--tlf-->" + "".join(f"<h3>{E(q)}</h3><p>{a}</p>" for q, a in faq) + "<!--/tlf-->", 1)

    def ld(m):
        d = json.loads(m[1])
        for g in d.get("@graph", [d]):
            if g.get("@type") == "FAQPage":
                qs = {q for q, _ in faq}
                g["mainEntity"] = [x for x in g["mainEntity"] if x["name"] not in qs and not x.get("_tl")]
                g["mainEntity"][:0] = [{"@type": "Question", "name": q,
                                        "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in faq]
        return f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>'
    s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, s, flags=re.S)
    if s != o:
        f.write_text(s, encoding="utf-8")
        return True
    return False


def main():
    dati = json.loads((ROOT / "data/livelli-testi.json").read_text(encoding="utf-8"))
    cambiate = [rel for rel, t in dati.items() if applica(rel, t)]
    if cambiate:
        sm = ROOT / "sitemap.xml"
        x = sm.read_text(encoding="utf-8")
        for rel in cambiate:
            x = re.sub(rf"(<loc>https://stipendioccnl\.it/{re.escape(rel)}/</loc><lastmod>)[^<]*", rf"\g<1>{OGGI}", x)
        sm.write_text(x, encoding="utf-8")
    print(len(cambiate), "pagine aggiornate")
    print("\n".join(cambiate), file=sys.stderr)


if __name__ == "__main__":
    main()

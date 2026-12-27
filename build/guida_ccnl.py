#!/usr/bin/env python3
"""Aggiunge alle pagine CCNL una guida "Che livello hai": per ogni livello chi rientra,
esempi di profili e valore dello scatto di anzianità, presi dai testi verificati delle
pagine livello (data/livelli-testi.json), più le regole su scatti e mensilità aggiuntive.
Blocco tra <!--gc--> e <!--/gc-->: si può rilanciare dopo ogni rigenerazione.
Uso: python3 scripts/guida_ccnl.py"""
import datetime as dt
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OGGI = dt.date.today().isoformat()
E = lambda s: html.escape(s, quote=False)
ROMANI = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7}

# Regole comuni del contratto, riassunte dai paragrafi già verificati delle pagine livello.
CCNL = {
    "commercio-terziario": {
        "sigla": "Commercio",
        "intro": "Il contratto ha un livello Quadri e sette livelli, dal 1° (il più alto) al 7°. "
                 "Il livello dipende dalle mansioni che svolgi: gli esempi sono presi dai profili elencati nel contratto.",
        "regole": [
            "Scatti di anzianità: uno ogni tre anni nella stessa azienda o nello stesso gruppo, fino a dieci. "
            "L'importo è fisso per livello, non è stato aumentato dai rinnovi e non può essere assorbito da aumenti di merito.",
            "Mensilità: 14. La quattordicesima si paga il 1° luglio ed è pari a una mensilità della retribuzione di fatto di giugno.",
            "Livelli di ingresso: l'aiutante commesso e gli addetti alle operazioni ausiliarie alla vendita nei self-service, "
            "ai magazzini di smistamento e all'e-commerce restano al 5° livello per i primi 18 mesi, poi passano al 4°.",
        ],
        "scatto": "Scatto",
    },
    "metalmeccanici": {
        "sigla": "Metalmeccanici",
        "intro": "Dal 2021 il contratto Federmeccanica-Assistal non usa più le vecchie categorie ma nove livelli "
                 "raggruppati in quattro campi di responsabilità: D (ruoli operativi), C (tecnico specifici), "
                 "B (specialistici e gestionali) e A (gestione del cambiamento e innovazione). Il livello dipende "
                 "dalle attività che svolgi, descritte qui in breve.",
        "regole": [
            "Aumenti periodici di anzianità: uno ogni due anni nella stessa azienda o nello stesso gruppo, fino a 5 bienni. "
            "Non possono essere assorbiti da aumenti di merito e partono dal primo giorno del mese dopo il biennio.",
            "Mensilità: 13. La tredicesima si paga alla vigilia di Natale; il contratto non prevede la quattordicesima.",
            "Livelli di ingresso: il D1 è il livello più basso (la vecchia 1ª categoria è stata eliminata dal 1° giugno 2021). "
            "Il diplomato passa al C3 dopo 24 mesi al C2; l'impiegato assunto con laurea, anche triennale, "
            "o con diploma ITS entra direttamente al C3 se svolge attività legate al titolo.",
        ],
        "scatto": "Aumento",
    },
}


def frasi(t):
    return re.split(r"(?<=[.])\s+(?=[A-ZÈ])", t)


def chi(rel, t):
    p = t["paragrafi"][0]
    fs = frasi(p)
    f = fs[1] if rel.endswith("/quadro") and len(fs) > 1 else fs[0]
    f = re.sub(r"^(Al (livello \w+|\d° livello)|Qui) ci sono ", "", f)
    f = re.sub(r"^Ci sono ", "", f)
    f = re.sub(r"^Il \d° è il livello più basso della scala: ci sono ", "Il livello più basso: ", f)
    return f[0].upper() + f[1:]


def scatto(t):
    for p in t["paragrafi"]:
        m = re.search(r"vale ([\d.,]+) € lordi al mese", p)
        if m:
            return m[1] + " €"
    return "–"


def nome(c, s, testo):
    if c == "commercio-terziario" and testo in ROMANI:
        return f"{ROMANI[testo]}° livello"
    return testo


def blocco(c, cfg, pagina, dati):
    voci = re.findall(rf'<td><a href="/stipendio-netto/{c}/([^/"]+)/">([^<]+)</a></td>', pagina)
    righe = []
    for s, testo in voci:
        t = dati.get(f"stipendio-netto/{c}/{s}")
        if not t:
            continue
        es = ", ".join(t.get("profili", [])[:3])
        righe.append(f'<tr><td><a href="/stipendio-netto/{c}/{s}/">{E(nome(c, s, testo))}</a></td>'
                     f'<td>{E(chi(f"stipendio-netto/{c}/{s}", t))}{(" Esempi: " + E(es) + ".") if es else ""}</td>'
                     f'<td class="n">{E(scatto(t))}</td></tr>')
    if not righe:
        return ""
    fonte = next(t["fonte"] for k, t in dati.items() if k.startswith(f"stipendio-netto/{c}/"))
    h = [f'<!--gc--><h2>Che livello hai nel CCNL {E(cfg["sigla"])}</h2>', f'<p>{E(cfg["intro"])}</p>',
         '<div class="tw"><table><thead><tr><th>Livello</th><th>Chi rientra</th>'
         f'<th class="n">{E(cfg["scatto"])}</th></tr></thead><tbody>' + "".join(righe) + "</tbody></table></div>",
         f'<h3>Scatti e mensilità nel CCNL {E(cfg["sigla"])}</h3>',
         "<ul>" + "".join(f"<li>{E(r)}</li>" for r in cfg["regole"]) + "</ul>",
         f'<p class="note">Fonte: <a href="{html.escape(fonte["url"])}" rel="noopener" target="_blank">{E(fonte["testo"])}</a>. '
         "Gli importi degli scatti sono lordi mensili e si aggiungono al minimo della tabella.</p><!--/gc-->"]
    return "".join(h)


def main():
    dati = json.loads((ROOT / "data/livelli-testi.json").read_text(encoding="utf-8"))
    cambiate = []
    for c, cfg in CCNL.items():
        f = ROOT / "stipendio-netto" / c / "index.html"
        s = o = f.read_text(encoding="utf-8")
        s = re.sub(r"<!--gc-->.*?<!--/gc-->", "", s, flags=re.S)
        b = blocco(c, cfg, s, dati)
        k = s.find('<div class="box"><b>Contratto ufficiale')
        if k < 0:
            k = s.find("<h2>Domande frequenti</h2>")
        if k < 0 or not b:
            raise SystemExit(f"{c}: punto di inserimento o dati non trovati")
        s = s[:k] + b + s[k:]
        if s != o:
            f.write_text(s, encoding="utf-8")
            cambiate.append(f"stipendio-netto/{c}")
    if cambiate:
        sm = ROOT / "sitemap.xml"
        x = sm.read_text(encoding="utf-8")
        for rel in cambiate:
            x = re.sub(rf"(<loc>https://stipendioccnl\.it/{re.escape(rel)}/</loc><lastmod>)[^<]*", rf"\g<1>{OGGI}", x)
        sm.write_text(x, encoding="utf-8")
    print(len(cambiate), "pagine aggiornate:", ", ".join(cambiate))


if __name__ == "__main__":
    main()

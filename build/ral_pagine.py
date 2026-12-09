# Pagine /ral-netto/<ral>/ (una per le RAL più cercate), dai numeri di ral.json.
# Usa /ral-netto/index.html già generato come guscio (testata, stili, footer).
# Aggiorna anche: link nella tabella di /ral-netto/, sitemap.xml, llms.txt. Idempotente.
import json, re, sys, html as H, datetime, subprocess
ROOT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/lordo-netto'
B = 'https://stipendioccnl.it'
T = json.load(open('/home/claude/build/ral.json'))
by = {x['ral']: x for x in T}
RAL = [20000, 22000, 24000, 25000, 26000, 28000, 30000, 32000, 35000, 40000, 45000, 50000, 60000]

def eur(v): return f'{round(v):,}'.replace(',', '.') + ' €'
def num(v): return f'{round(v):,}'.replace(',', '.')
def esc(s): return H.escape(s, quote=True)

shell = open(f'{ROOT}/ral-netto/index.html', encoding='utf-8').read()
shell = re.sub(r'<tr id="ral-(\d+)"><td><a href="[^"]*">(.*?)</a></td>', r'<tr id="ral-\1"><td>\2</td>', shell)  # base pulita
pre, rest = shell.split('<main class="w">', 1)
post = rest[rest.index('</main>'):]

def head(h, title, desc, path, ld):
    h = re.sub(r'<title>.*?</title>', f'<title>{esc(title)}</title>', h)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">', h)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{B}{path}">', h)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(title)}">', h)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(desc)}">', h)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{B}{path}">', h)
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: f'<script type="application/ld+json">{ld}</script>', h, count=1, flags=re.S)
    return h

def scaglione(imp):
    return 23 if imp <= 28000 else 33 if imp <= 50000 else 43

def pagina(r):
    x = by[r]; nx = next(y for y in T if y['ral'] > r)
    path = f'/ral-netto/{r}/'
    d = nx['netA'] - x['netA']; dl = nx['ral'] - r
    imp = r - x['inps']; sc = scaglione(imp)
    vicine = [v for v in RAL if v != r]
    atteso = (1 - 0.0919) * (1 - sc / 100 - 0.0253)
    nota = (' La quota è più bassa di quanto direbbe la sola aliquota perché, salendo, calano le detrazioni e il taglio del cuneo.'
            if d / dl < atteso - 0.03 else '')
    title = f'RAL {num(r)} euro: stipendio netto 2026 al mese'
    desc = (f'Con {num(r)} euro lordi nel 2026 il netto è circa {eur(x["m13"])} al mese su 13 mensilità '
            f'({eur(x["m14"])} su 14), {eur(x["netA"])} all\'anno. Il calcolo voce per voce.')
    qs = [
        (f'Quanto è il netto di {num(r)} euro lordi al mese?',
         f'Circa {eur(x["m13"])} al mese su 13 mensilità, oppure {eur(x["m14"])} su 14. In un anno il netto è circa {eur(x["netA"])}. Vale per un dipendente privato senza familiari a carico, con addizionali medie.'),
        (f'Quante tasse si pagano su {num(r)} euro lordi?',
         f'Circa {eur(x["inps"])} di contributi INPS, {eur(x["irpef"])} di IRPEF dopo detrazioni e taglio del cuneo, {eur(x["add"])} di addizionali regionale e comunale. In totale {eur(x["inps"]+x["irpef"]+x["add"])}.'),
        (f'Quanto rendono {num(dl)} euro lordi in più partendo da {num(r)}?',
         f'Passando a {num(nx["ral"])} euro il netto annuo sale di circa {eur(d)}: restano {round(d/dl*100)} euro ogni 100 di aumento lordo.'),
    ]
    faqhtml = '<h2>Domande frequenti</h2>' + ''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in qs)
    links = ' · '.join(f'<a href="/ral-netto/{v}/">{num(v)}</a>' for v in vicine)
    body = f'''<div class="crumb"><a href="/ral-netto/">RAL netto</a> › {num(r)} euro</div><h1>RAL {num(r)} euro: quanto è il netto nel 2026</h1>
<p class="lead">Con una RAL di {num(r)} euro il netto 2026 è di circa <b>{eur(x["m13"])} al mese</b> su 13 mensilità, {eur(x["m14"])} se il contratto prevede la quattordicesima. In un anno restano circa {eur(x["netA"])}.</p>
<h2>Da {num(r)} euro lordi al netto</h2>
<table><tbody>
<tr><td>RAL</td><td class="n">{eur(r)}</td></tr>
<tr><td>Contributi INPS (9,19%)</td><td class="n">− {eur(x["inps"])}</td></tr>
<tr><td>IRPEF netta, dopo detrazioni e cuneo</td><td class="n">− {eur(x["irpef"])}</td></tr>
<tr><td>Addizionali regionale e comunale</td><td class="n">− {eur(x["add"])}</td></tr>
<tr class="me"><td><b>Netto annuo</b></td><td class="n"><b>{eur(x["netA"])}</b></td></tr>
<tr><td>Netto al mese, 13 mensilità</td><td class="n">{eur(x["m13"])}</td></tr>
<tr><td>Netto al mese, 14 mensilità</td><td class="n">{eur(x["m14"])}</td></tr>
</tbody></table>
<p>Su {num(r)} euro lordi restano in tasca circa {round(x["netA"]/r*100)} euro ogni 100. Il reddito imponibile, tolti i contributi, è di circa {eur(imp)}: l'ultimo euro cade nello scaglione IRPEF del {sc}%.</p>
<h2>Se la RAL sale a {num(nx["ral"])} euro</h2>
<p>Con {num(dl)} euro lordi in più il netto annuo diventa {eur(nx["netA"])}, cioè {eur(d)} in più: {round(d/dl*100)} euro ogni 100 di aumento. Al mese, su 13 mensilità, la busta passa da {eur(x["m13"])} a {eur(nx["m13"])}.{nota}</p>
<h2>Cosa può cambiare il tuo netto</h2>
<p>Il calcolo vale per un dipendente del settore privato, senza familiari a carico, con addizionale regionale 1,73% e comunale 0,8%. Le addizionali cambiano da comune a comune; familiari a carico, fondo pensione, straordinari e premi spostano il risultato. Tredicesima e quattordicesima nette sono più basse di una busta ordinaria, perché su di esse non si applicano le detrazioni: i dettagli sono nella <a href="/tredicesima-netta/">pagina sulla tredicesima</a>.</p>
<a class="cta" href="/">Calcola il netto con il tuo comune</a>
<h2>Altre RAL</h2>
<p>{links}. Tutte le cifre da 12.000 a 100.000 euro sono nella <a href="/ral-netto/">tabella RAL netto</a>; per il percorso inverso c'è la <a href="/netto-lordo/">tabella netto a lordo</a>, per il costo del dipendente la pagina <a href="/costo-azienda/">costo azienda</a>.</p>
{faqhtml}'''
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{B}/"},
            {"@type": "ListItem", "position": 2, "name": "RAL netto", "item": f"{B}/ral-netto/"},
            {"@type": "ListItem", "position": 3, "name": f"RAL {num(r)} euro", "item": f"{B}{path}"}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qs]}
    ]}, ensure_ascii=False).replace('</', '<\\/')
    out = head(pre, title, desc, path, ld) + '<main class="w">' + body + post
    import os; os.makedirs(f'{ROOT}{path}', exist_ok=True)
    open(f'{ROOT}{path}index.html', 'w', encoding='utf-8').write(out)
    return path, title, desc

paths = [pagina(r) for r in RAL]

# link dalla tabella di /ral-netto/
p = f'{ROOT}/ral-netto/index.html'; s = open(p, encoding='utf-8').read()
s = re.sub(r'<tr id="ral-(\d+)"><td><a href="[^"]*">(.*?)</a></td>', r'<tr id="ral-\1"><td>\2</td>', s)
for r in RAL:
    s = s.replace(f'<tr id="ral-{r}"><td>{eur(r)}</td>', f'<tr id="ral-{r}"><td><a href="/ral-netto/{r}/">{eur(r)}</a></td>')
open(p, 'w', encoding='utf-8').write(s)

# sitemap: aggiunge le pagine mancanti (lastmod oggi per le nuove o cambiate)
oggi = datetime.date.today().isoformat()
def git(*a): return subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True)
sp = f'{ROOT}/sitemap.xml'; sm = open(sp).read()
for path, _, _ in paths + [('/ral-netto/', 0, 0)]:
    f = f'{path.lstrip("/")}index.html'
    cambiata = git('ls-files', '--error-unmatch', f).returncode != 0 or git('diff', '--quiet', 'HEAD', '--', f).returncode != 0
    loc = f'<url><loc>{B}{path}</loc>'
    m = re.search(re.escape(loc) + r'<lastmod>(.*?)</lastmod></url>\n', sm)
    if m and cambiata: sm = sm.replace(m.group(0), f'{loc}<lastmod>{oggi}</lastmod></url>\n')
    elif not m: sm = sm.replace('</urlset>', f'{loc}<lastmod>{oggi}</lastmod></url>\n</urlset>')
open(sp, 'w').write(sm)

# llms.txt: una riga con le pagine per RAL, sotto la voce RAL netto
lp = f'{ROOT}/llms.txt'; l = open(lp, encoding='utf-8').read()
l = re.sub(r'\n- Netto per singola RAL:.*', '', l)
riga = '- Netto per singola RAL: ' + ', '.join(f'[{num(r)} euro]({B}/ral-netto/{r}/)' for r in RAL) + '.'
l = re.sub(r'(- \[RAL netto 2026\]\(https://stipendioccnl.it/ral-netto/\)[^\n]*)', lambda m: m.group(1) + '\n' + riga, l, count=1)
open(lp, 'w', encoding='utf-8').write(l)

# controllo SEO delle pagine nuove (stesse regole di finish.py)
err = []
tit = {}
for path, title, desc in paths:
    t = open(f'{ROOT}{path}index.html', encoding='utf-8').read()
    if len(re.findall(r'<h1[^>]*>', t)) != 1: err.append(f'{path}: h1')
    if len(title) > 60: err.append(f'{path}: titolo {len(title)}')
    if not 70 <= len(desc) <= 160: err.append(f'{path}: descrizione {len(desc)}')
    if re.findall(r'<link rel="canonical" href="(.*?)"', t) != [f'{B}{path}']: err.append(f'{path}: canonical')
    for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S): json.loads(b.replace('<\\/', '</'))
    tit.setdefault(title, []).append(path)
err += [f'titolo duplicato {k}' for k, v in tit.items() if len(v) > 1]
print(f'RAL: {len(paths)} pagine, {len(err)} errori')
for e in err: print('  ERRORE', e)
sys.exit(1 if err else 0)

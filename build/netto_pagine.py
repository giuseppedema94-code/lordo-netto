# Pagine /netto-lordo/<netto>/ (una per i netti mensili più cercati), dai numeri di nettolordo.json.
# Usa /netto-lordo/index.html già generato come guscio (testata, stili, footer).
# Aggiorna anche: link nella tabella di /netto-lordo/, sitemap.xml, llms.txt. Idempotente.
import json, re, sys, os, html as H, datetime, subprocess
ROOT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/lordo-netto'
B = 'https://stipendioccnl.it'
T = json.load(open('/home/claude/build/nettolordo.json'))
by = {x['net']: x for x in T}
NET = [1200, 1300, 1400, 1500, 1600, 1700, 1800, 2000, 2200, 2500, 3000]

def eur(v): return f'{round(v):,}'.replace(',', '.') + ' €'
def num(v): return f'{round(v):,}'.replace(',', '.')
def esc(s): return H.escape(s, quote=True)

shell = open(f'{ROOT}/netto-lordo/index.html', encoding='utf-8').read()
shell = re.sub(r'<tr><td><a href="/netto-lordo/\d+/">(.*?)</a></td>', r'<tr><td>\1</td>', shell)  # base pulita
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

def pagina(n):
    x = by[n]; nx = next(y for y in T if y['net'] > n)
    path = f'/netto-lordo/{n}/'
    dn = nx['net'] - n; dr = nx['r13'] - x['r13']
    tred = x['netA'] - 12 * n
    m14 = x['r14'] / 14
    title = f'{num(n)} euro netti al mese: quanto lordo nel 2026'
    desc = (f'Per {num(n)} euro netti al mese nel 2026 serve una RAL di circa {eur(x["r13"])} su 13 mensilità '
            f'({eur(x["lordoM"])} lordi al mese), {eur(x["r14"])} su 14.')
    qs = [
        (f'{num(n)} euro netti quanto sono lordi?',
         f'Circa {eur(x["lordoM"])} lordi al mese, cioè una RAL di {eur(x["r13"])} su 13 mensilità. Con 14 mensilità la RAL è di circa {eur(x["r14"])}. Vale per un dipendente privato senza familiari a carico, con addizionali medie.'),
        (f'Che RAL serve per prendere {num(n)} euro netti al mese?',
         f'{eur(x["r13"])} se lo stipendio è pagato in 13 mensilità, {eur(x["r14"])} se il contratto prevede anche la quattordicesima (per esempio Commercio o Turismo).'),
        (f'Quanto serve di lordo per passare da {num(n)} a {num(nx["net"])} euro netti?',
         f'La RAL deve salire di circa {eur(dr)}, da {eur(x["r13"])} a {eur(nx["r13"])}: per {num(dn)} euro netti in più al mese servono {eur(dr/13)} lordi in più al mese.'),
    ]
    faqhtml = '<h2>Domande frequenti</h2>' + ''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q, a in qs)
    links = ' · '.join(f'<a href="/netto-lordo/{v}/">{num(v)} €</a>' for v in NET if v != n)
    body = f'''<div class="crumb"><a href="/netto-lordo/">Netto a lordo</a> › {num(n)} euro netti</div><h1>{num(n)} euro netti al mese: quanto lordo serve</h1>
<p class="lead">Per avere {num(n)} euro netti in busta nel 2026 serve una RAL di circa <b>{eur(x["r13"])}</b> su 13 mensilità, cioè {eur(x["lordoM"])} lordi al mese. Se il contratto paga anche la quattordicesima, la RAL sale a {eur(x["r14"])}.</p>
<h2>Il lordo che serve per {num(n)} euro netti</h2>
<table><tbody>
<tr><td>Netto in una busta ordinaria</td><td class="n">{eur(n)}</td></tr>
<tr class="me"><td><b>RAL, 13 mensilità</b></td><td class="n"><b>{eur(x["r13"])}</b></td></tr>
<tr><td>Lordo al mese, 13 mensilità</td><td class="n">{eur(x["lordoM"])}</td></tr>
<tr><td>RAL, 14 mensilità</td><td class="n">{eur(x["r14"])}</td></tr>
<tr><td>Lordo al mese, 14 mensilità</td><td class="n">{eur(m14)}</td></tr>
<tr><td>Netto annuo con 13 mensilità</td><td class="n">{eur(x["netA"])}</td></tr>
</tbody></table>
<p>Il netto annuo non è {num(n)} × 13. La tredicesima netta è più bassa di una busta normale, circa {eur(tred)}, perché su di essa non si applicano le detrazioni da lavoro: i dettagli sono nella <a href="/tredicesima-netta/">pagina sulla tredicesima</a>.</p>
<h2>Se vuoi {num(nx["net"])} euro netti</h2>
<p>Per {num(dn)} euro netti in più al mese la RAL deve salire a {eur(nx["r13"])}: {eur(dr)} lordi in più all'anno, circa {eur(dr/13)} al mese. Più sale il reddito, più lordo serve per ogni euro netto in più, perché crescono le aliquote IRPEF e calano detrazioni e taglio del cuneo.</p>
<h2>Cosa può cambiare il risultato</h2>
<p>Il calcolo vale per un dipendente del settore privato, contributi INPS 9,19%, senza familiari a carico, con addizionale regionale 1,73% e comunale 0,8%. Con un altro comune, figli o coniuge a carico, un fondo pensione o i contributi da statale la RAL necessaria cambia. Nel calcolatore puoi inserire la tua situazione e partire dal netto che vuoi.</p>
<a class="cta" href="/#netto-lordo">Calcola il lordo dal tuo netto</a>
<h2>Altri netti</h2>
<p>{links}. Tutti i netti da 1.000 a 4.000 euro sono nella <a href="/netto-lordo/">tabella netto a lordo</a>; per il percorso inverso c'è la <a href="/ral-netto/">tabella RAL netto</a>, per i minimi dei contratti l'<a href="/stipendio-netto/">elenco dei CCNL</a>.</p>
{faqhtml}'''
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{B}/"},
            {"@type": "ListItem", "position": 2, "name": "Netto a lordo", "item": f"{B}/netto-lordo/"},
            {"@type": "ListItem", "position": 3, "name": f"{num(n)} euro netti", "item": f"{B}{path}"}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qs]}
    ]}, ensure_ascii=False).replace('</', '<\\/')
    out = head(pre, title, desc, path, ld) + '<main class="w">' + body + post
    os.makedirs(f'{ROOT}{path}', exist_ok=True)
    open(f'{ROOT}{path}index.html', 'w', encoding='utf-8').write(out)
    return path, title, desc

paths = [pagina(n) for n in NET]

# link dalla tabella di /netto-lordo/
p = f'{ROOT}/netto-lordo/index.html'; s = open(p, encoding='utf-8').read()
s = re.sub(r'<tr><td><a href="/netto-lordo/\d+/">(.*?)</a></td>', r'<tr><td>\1</td>', s)
for n in NET:
    s = s.replace(f'<tr><td>{eur(n)}</td>', f'<tr><td><a href="/netto-lordo/{n}/">{eur(n)}</a></td>', 1)
open(p, 'w', encoding='utf-8').write(s)

# sitemap: aggiunge le pagine mancanti (lastmod oggi per le nuove o cambiate)
oggi = datetime.date.today().isoformat()
def git(*a): return subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True)
sp = f'{ROOT}/sitemap.xml'; sm = open(sp).read()
for path, _, _ in paths + [('/netto-lordo/', 0, 0)]:
    f = f'{path.lstrip("/")}index.html'
    cambiata = git('ls-files', '--error-unmatch', f).returncode != 0 or git('diff', '--quiet', 'HEAD', '--', f).returncode != 0
    loc = f'<url><loc>{B}{path}</loc>'
    m = re.search(re.escape(loc) + r'<lastmod>(.*?)</lastmod></url>\n', sm)
    if m and cambiata: sm = sm.replace(m.group(0), f'{loc}<lastmod>{oggi}</lastmod></url>\n')
    elif not m: sm = sm.replace('</urlset>', f'{loc}<lastmod>{oggi}</lastmod></url>\n</urlset>')
open(sp, 'w').write(sm)

# llms.txt: una riga con le pagine per netto, sotto la voce Netto a lordo tabella
lp = f'{ROOT}/llms.txt'; l = open(lp, encoding='utf-8').read()
l = re.sub(r'\n- Lordo per singolo netto mensile:.*', '', l)
riga = '- Lordo per singolo netto mensile: ' + ', '.join(f'[{num(n)} euro netti]({B}/netto-lordo/{n}/)' for n in NET) + '.'
l = re.sub(r'(- \[Netto a lordo 2026, tabella\]\(https://stipendioccnl.it/netto-lordo/\)[^\n]*)', lambda m: m.group(1) + '\n' + riga, l, count=1)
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
print(f'Netto-lordo: {len(paths)} pagine, {len(err)} errori')
for e in err: print('  ERRORE', e)
sys.exit(1 if err else 0)

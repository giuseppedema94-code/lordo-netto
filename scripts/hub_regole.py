"""Testo in più per le 4 pagine indice delle regole (preavviso, comporto, ferie, prova).
Blocco tra <!--hr--> e <!--/hr--> prima delle FAQ, FAQ in più tra <!--hrf--> e <!--/hrf-->, anche nel JSON-LD.
Idempotente: python3 scripts/hub_regole.py [radice del sito]"""
import json, re, sys, html as H

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'

T = {
'preavviso': {
 'h2': 'Come si conta e cosa succede nel frattempo',
 'p': [
  'I giorni di preavviso sono di calendario, salvo che il CCNL dica altro. Alcuni contratti lo fanno partire dalla metà o dalla fine del mese: la data esatta è nella tabella del tuo CCNL.',
  'Se ti licenziano e durante il preavviso ti ammali, il preavviso si ferma fino alla guarigione, nei limiti del <a href="/comporto-malattia/">comporto</a> (art. 2110 c.c.).',
  'Se l\'azienda non ti fa lavorare il preavviso, ti paga l\'indennità sostitutiva: la retribuzione dei giorni mancanti, con i contributi e la tassazione separata prevista per il TFR.',
  'Dal 12 gennaio 2025 (legge 203/2024) un\'assenza ingiustificata più lunga del termine del CCNL, o di 15 giorni se il CCNL non lo fissa, può essere comunicata dall\'azienda all\'Ispettorato del lavoro: il rapporto si chiude come se ti fossi dimesso, quindi senza <a href="/calcolo-naspi/">NASpI</a>.',
 ],
 'faq': [
  ('Se l\'azienda rinuncia al mio preavviso deve pagarmi i giorni?', 'Di regola no. Per la Cassazione (ord. 27934/2021), se ti dimetti e l\'azienda ti lascia andare subito non deve pagarti i giorni rimasti, salvo che il CCNL preveda diversamente.'),
  ('La malattia allunga il preavviso?', 'Sì, se il preavviso è di licenziamento: la malattia lo sospende fino alla guarigione, entro il periodo di comporto.'),
  ('Se mi dimetto prendo la NASpI?', 'Solo se le dimissioni sono per giusta causa (per esempio stipendi non pagati) o se arrivano durante il periodo tutelato di maternità o paternità.'),
 ]},
'comporto-malattia': {
 'h2': 'Cosa succede durante la malattia',
 'p': [
  'Il medico invia il certificato all\'INPS per via telematica. Tu avvisi subito l\'azienda dell\'assenza e le comunichi il numero di protocollo, se il CCNL lo chiede.',
  'Chi lavora nel privato deve essere reperibile per la visita fiscale dalle 10 alle 12 e dalle 17 alle 19, tutti i giorni, festivi compresi.',
  'Per chi ha diritto all\'indennità INPS: niente nei primi 3 giorni (carenza), 50% della retribuzione media giornaliera dal 4° al 20° giorno, 66,66% dal 21° al 180°. Molti CCNL fanno pagare all\'azienda la carenza e un\'integrazione fino al 100%.',
  'Il comporto può essere secco, cioè riferito a una sola malattia lunga, o per sommatoria, cioè la somma di tutte le assenze in un arco di tempo fissato dal CCNL (per esempio 3 anni).',
 ],
 'faq': [
  ('Quanto mi pagano quando sono in malattia?', 'Con l\'indennità INPS: 50% dal 4° al 20° giorno e 66,66% dal 21° al 180°. I primi 3 giorni e l\'integrazione fino al 100% dipendono dal CCNL.'),
  ('Cosa succede quando finisce il comporto?', 'Se il CCNL la prevede, puoi chiedere un\'aspettativa non retribuita prima della scadenza. Altrimenti l\'azienda può licenziarti, pagando preavviso e TFR.'),
  ('Che differenza c\'è tra comporto secco e per sommatoria?', 'Il secco conta una sola malattia continuativa; quello per sommatoria somma tutte le assenze per malattia in un periodo stabilito dal CCNL.'),
 ]},
'ferie-permessi': {
 'h2': 'Ferie in casi particolari',
 'p': [
  'Il periodo delle ferie lo decide l\'azienda, tenendo conto delle esigenze di lavoro e delle tue, e deve comunicartelo prima (art. 2109 c.c.).',
  'Se ti ammali durante le ferie e mandi il certificato, i giorni di malattia non si contano come ferie (Corte costituzionale, sentenza 616/1987).',
  'Le ferie maturano anche durante il congedo di maternità obbligatorio, la malattia entro il comporto e l\'infortunio. Non maturano durante l\'aspettativa non retribuita e il congedo parentale (art. 34 D.Lgs. 151/2001).',
  'A fine rapporto le ferie e i permessi non goduti ti vengono pagati nell\'ultima busta paga, con tasse e contributi.',
 ],
 'faq': [
  ('Se mi ammalo in ferie perdo i giorni?', 'No. Con il certificato medico la malattia interrompe le ferie e quei giorni restano da godere.'),
  ('Chi decide quando vado in ferie?', 'L\'azienda, tenendo conto anche delle tue esigenze e avvisandoti prima. Almeno 2 settimane vanno concesse nell\'anno, se le chiedi.'),
  ('Le ferie maturano durante il congedo parentale?', 'No. Il congedo parentale conta per l\'anzianità ma non per ferie e tredicesima. Maturano invece durante il congedo di maternità obbligatorio.'),
 ]},
'periodo-di-prova': {
 'h2': 'Contratti a termine e rinnovi',
 'p': [
  'Nei contratti a tempo determinato la prova è di 1 giorno ogni 15 di calendario: almeno 2 e al massimo 15 giorni se il contratto dura fino a 6 mesi, al massimo 30 se dura da 6 a 12 mesi (legge 203/2024). Il CCNL può prevedere condizioni migliori.',
  'Se il contratto viene rinnovato per le stesse mansioni, la prova non si può ripetere (D.Lgs. 104/2022).',
  'Finita la prova senza recesso, l\'assunzione diventa definitiva e i mesi di prova contano per l\'anzianità (art. 2096 c.c.).',
  'Il recesso in prova non va motivato, ma è nullo se è discriminatorio o se non ti è stato davvero permesso di svolgere le mansioni previste.',
 ],
 'faq': [
  ('Quanto dura la prova in un contratto a tempo determinato?', '1 giorno ogni 15 di calendario: da 2 a 15 giorni per contratti fino a 6 mesi, fino a 30 giorni per contratti da 6 a 12 mesi.'),
  ('Se mi rinnovano il contratto devo rifare la prova?', 'No, se le mansioni sono le stesse la prova non si può ripetere.'),
  ('L\'azienda deve motivare il licenziamento in prova?', 'No, ma il recesso è nullo se è discriminatorio o se non hai potuto davvero provare le mansioni.'),
 ]},
}

for slug, d in T.items():
    f = f'{ROOT}/{slug}/index.html'
    s = open(f, encoding='utf-8').read()
    s = re.sub(r'<!--hr-->.*?<!--/hr-->', '', s, flags=re.S)
    s = re.sub(r'<!--hrf-->.*?<!--/hrf-->', '', s, flags=re.S)
    block = '<!--hr--><h2>' + d['h2'] + '</h2>' + ''.join(f'<p>{p}</p>' for p in d['p']) + '<!--/hr-->'
    assert s.count('<h2>Domande frequenti</h2>') == 1, f
    s = s.replace('<h2>Domande frequenti</h2>', block + '<h2>Domande frequenti</h2>')
    faq = '<!--hrf-->' + ''.join(f'<h3>{q}</h3><p>{a}</p>' for q, a in d['faq']) + '<!--/hrf-->'
    i = s.index('</main>')
    s = s[:i] + faq + s[i:]
    # JSON-LD
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, flags=re.S)
    ld = json.loads(m.group(1))
    fp = next(g for g in ld['@graph'] if g['@type'] == 'FAQPage')
    names = {q for q, _ in d['faq']}
    fp['mainEntity'] = [e for e in fp['mainEntity'] if e['name'] not in names] + [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in d['faq']]
    s = s[:m.start(1)] + json.dumps(ld, ensure_ascii=False) + s[m.end(1):]
    open(f, 'w', encoding='utf-8').write(s)
    print('ok', slug)

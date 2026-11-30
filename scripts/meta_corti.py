"""Title (<=60) e description (<=160) per le pagine comporto, prova, preavviso e ferie:
prende la prima variante che sta nel limite. Usato da comporto.py, prova.py, preavviso.py, ferie.py."""


def corto(breve):
    """Nome del CCNL senza la coda dopo la virgola: 'Logistica, trasporto merci e spedizione' -> 'Logistica'."""
    return breve.split(",")[0]


def primo(varianti, limite):
    for v in varianti:
        if len(v) <= limite:
            return v
    return varianti[-1]


def titolo(prima, breve, dopo, prima_corta=None):
    """prima='Comporto malattia', dopo=': quanti giorni'."""
    nomi = [breve, corto(breve)]
    if prima_corta and len(f"{prima} {breve} 2026{dopo}") > 60:
        prima = prima_corta
    return primo([f"{prima} CCNL {n} 2026{dopo}" for n in nomi]
                 + [f"{prima} {n} 2026{dopo}" for n in nomi]
                 + [f"{prima} CCNL {n} 2026" for n in nomi]
                 + [f"{prima} {n} 2026" for n in nomi], 60)


def descrizione(varianti):
    """Varianti dalla più completa alla più corta; aggiunge le versioni senza la frase finale sulla tabella."""
    tutte = []
    for v in varianti:
        tutte.append(v)
        tutte.append(v.replace(" Tabella con l'articolo del contratto.", " Con l'articolo del CCNL.")
                      .replace(" Tabella per livello con l'articolo del contratto.", " Tabella per livello e articolo del CCNL."))
    for v in varianti:
        tutte.append(v.split(" Tabella")[0])
    return primo(tutte, 160)

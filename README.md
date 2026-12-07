# aste-portale

Storico degli annunci di vendite giudiziarie immobiliari dalla **Banca Dati Aste Giudiziarie** del Ministero della Giustizia (Portale delle Vendite Pubbliche): prezzo base, offerta minima, data della vendita, tribunale, procedura, ubicazione e tipologia del bene, link all'annuncio ufficiale.

## Come si aggiorna

La ricerca del Portale è protetta da reCAPTCHA, quindi non viene interrogata in automatico. Gli annunci si aggiornano con l'export ufficiale:

1. sulla Banca Dati Aste Giudiziarie fai la ricerca (es. tutta Italia, categoria immobili) e premi **Esporta file**: si scarica `ricerca_annunci.csv`;
2. su GitHub apri la cartella `importa/` → **Add file → Upload files** e carica il CSV;
3. il workflow `Importa aste` parte da solo, unisce gli annunci a `dati/aste.csv` (senza doppioni) e toglie il file da `importa/`.

## File

| File | Contenuto |
|---|---|
| `dati/aste.csv` | Tutti gli annunci importati, con le colonne dell'export (nomi in minuscolo), `chiave` (identificativo dell'annuncio), `prima_vista` e `ultima_vista` (date degli export in cui compare) |

Un annuncio che non compare più negli export recenti è una vendita conclusa o rinviata: `ultima_vista` dice fino a quando era attivo.

Nota d'uso: riprendere foto, perizie e testi integrali richiede di verificare le condizioni dei siti di pubblicità e dei professionisti delegati; nei documenti delle procedure possono comparire dati personali dei debitori, che non vanno ripubblicati. Fonte: Ministero della Giustizia - Portale delle Vendite Pubbliche.

## Sfratti

Provvedimenti di sfratto emessi per causa (necessità del locatore, finita locazione, morosità), separati tra comune capoluogo e resto della provincia, richieste di esecuzione e sfratti eseguiti, per provincia e regione dal 2004. Fonte: Ministero dell'Interno - Ufficio Centrale di Statistica, indagine INT 00004 "Procedure di rilascio di immobili ad uso abitativo" (pubblicazione annuale, livello minimo provinciale).

| File | Contenuto |
|---|---|
| `dati/sfratti/sfratti_province.csv` | anno, provincia, codice e sigla Istat, provvedimenti per causa (capoluogo / resto provincia), totale, richieste di esecuzione, sfratti eseguiti |
| `dati/sfratti/sfratti_regioni.csv` | stesse colonne per regione e per l'Italia |
| `dati/sfratti/originali/` | file scaricati dal sito della fonte |

La colonna `fonte` vale `pubblicazione` per i dati letti dai file del Ministero. Per il 2020 i file pubblicati dal Ministero sono danneggiati: totale, richieste di esecuzione e sfratti eseguiti sono ricavati dalle variazioni % pubblicate nell'edizione 2021 (`fonte` = ricavato dalle variazioni % dell'anno successivo), le cause restano vuote.

Il workflow `sfratti.yml` ogni lunedì cerca sul sito dell'Ufficio Centrale di Statistica le pubblicazioni degli anni mancanti e ricostruisce le tabelle con tutti gli anni. Il sito rifiuta le richieste dai server di GitHub: lo script `scarica_sfratti.py` passa allora da un proxy pubblico italiano (elenchi aggiornati di proxifly e proxyscrape; il collegamento resta HTTPS con verifica del certificato, quindi il proxy non può leggere né modificare i dati). Se nessun proxy funziona riprova la settimana dopo. In alternativa il file annuale (zip con Excel o PDF, così come scaricato) si può caricare a mano nella cartella `importa/sfratti/`.

# aste-portale-immobiliare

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

Provvedimenti di sfratto emessi (per morosità, finita locazione, necessità del locatore), richieste di esecuzione e sfratti eseguiti, per provincia (capoluogo e resto della provincia). Fonte: Ministero dell'Interno - Ufficio Centrale di Statistica, pubblicazione annuale.

Il sito della fonte non risponde ai server di GitHub, quindi il file annuale si carica a mano nella cartella `importa/sfratti/` (Excel, CSV o PDF): il workflow `sfratti.yml` lo converte in CSV in `dati/sfratti/` e conserva l'originale in `dati/sfratti/originali/`.

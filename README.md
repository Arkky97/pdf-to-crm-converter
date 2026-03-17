# PDF to CRM Converter — Specifiche Tecniche

> Convertire PDF eterogenei (anche solo immagine/scansione) in CSV/Excel coerenti, importabili nel CRM Zanardo, senza interventi manuali sui PDF.

---

## Obiettivo

Partendo da PDF con formati diversi (rubrica contatti, liste aziende, storico attività CRM), generare uno o più file `CSV/Excel` con schema unificato, pronti per l'import nel CRM del cliente Zanardo.

---

## Input

PDF multipli, strutturati nelle seguenti tipologie:

| Formato | Descrizione | File di riferimento |
|---|---|---|
| `rubrica_contatti` | Nome, Cognome, Organizzazione, Ruolo, email, telefono, indirizzo, CAP, città, provincia, settore | KM_C450i26030516010 |
| `aziende_plastiche` | Nome Azienda, Indirizzo, CAP, Città, Provincia, Telefono, Resp. SPED.LOG., E-mail, Descrizione | KM_C450i26030516041 |
| `aziende_friuli` | Azienda, Descrizione società, Città, Prov., Telefono, Note | KM_C450i26030516020 |
| `aziende_venezia` | Azienda, Città (es. VENEZIA) | KM_C450i26030516030 |
| `aziende_vini` | Società, Indirizzo, Telefono, E-mail, Produzione, Contatti, Note-Azioni | KM_C450i26030516061 |
| `attivita_crm` | Azienda, Data, Attività, In carico a, Descrizione attività, Note | KM_C450i26030516011 |
| `generic` | Fallback per formati non riconosciuti | — |

I PDF possono essere:
- **text-based** (layer testo presente)
- **image-based / scansioni** (OCR assente o non leggibile)

---

## Output

### 1. `contatti.csv` — schema master

| Campo | Fonte |
|---|---|
| `ragione_sociale` | Organizzazione / Nome Azienda / Azienda / Società |
| `nome_contatto` | Nome + Cognome / Resp. SPED.LOG. / Contatti |
| `email` | email / E-mail |
| `telefono` | telefono / Telefono |
| `indirizzo` | Indirizzo |
| `cap` | CAP |
| `citta` | Città / Citt |
| `provincia` | Prov. / Provincia |
| `settore` | settore / Descrizione / Produzione |
| `note` | Note / Note-Azioni / campi extra concatenati con ` | ` |
| `file_origine` | nome file sorgente |

### 2. `attivita.csv` — timeline CRM (solo per formato `attivita_crm`)

| Campo | Fonte |
|---|---|
| `ragione_sociale` | Azienda |
| `data` | Data |
| `tipo_attivita` | Attività |
| `in_carico_a` | In carico a |
| `descrizione` | Descrizione attività |
| `note` | Note |
| `file_origine` | nome file sorgente |

---

## Architettura

### Layer 1 — OCR + estrazione layout

Obiettivo: ottenere per ogni pagina una matrice di celle (tabella), anche se il PDF è solo immagine.

**Approccio consigliato (in ordine di preferenza):**

1. **Cloud OCR con layout** (scelta primaria):
   - Google Cloud Vision Document AI
   - Azure Form Recognizer
   - AWS Textract
   - Requisito: output tabelle strutturate (celle con coordinate).

2. **Self-hosted** (alternativa):
   - Tesseract + Camelot / Tabula / LayoutParser su immagini per pagina.

**Output atteso per pagina:**

```json
{
  "file": "KM_C450i26030516041.pdf",
  "page": 1,
  "tables": [
    {
      "rows": [
        ["Nome Azienda", "Indirizzo", "CAP", "Città", "Provincia", "Telefono"],
        ["ACME SRL", "Via Roma 1", "35100", "Padova", "PD", "049123456"]
      ]
    }
  ]
}
```

---

### Layer 2 — Classificazione formato

Obiettivo: riconoscere il tipo di tabella per scegliere il parser corretto.

**Strategia ibrida:**

#### Regole deterministiche (header matching)

```
"Nome Cognome Organizzazione"         → rubrica_contatti
"Nome Azienda Indirizzo CAP"          → aziende_plastiche
"Azienda Descrizione societ"          → aziende_friuli
"Azienda Citt" (solo 2 col)           → aziende_venezia
"Societ Indirizzo Telefono E-mail"    → aziende_vini
"Attività Azienda In carico a Data"   → attivita_crm
```

#### Fallback ML
- Classificatore leggero (TF-IDF o cosine similarity sulle prime N celle).
- Se score < soglia → formato `generic`.

---

### Layer 3 — Parser per formato (switch-case)

Per ogni `format_type`, una funzione `parse_<format_type>(table)` che:
- Prende header + rows dalla tabella.
- Mappa le colonne sullo schema output standard.
- Applica cleaning base: trim, normalizzazione CAP a 5 cifre, concatenazione `note`.
- Se mancano campi: lascia vuoti (non inventare).
- Se più contatti per stessa azienda: più righe con stesso `ragione_sociale`.

#### Mapping per formato

**`rubrica_contatti`**
```
ragione_sociale  ← Organizzazione / Azienda, Istituzione ecc.
nome_contatto    ← Nome + Cognome
email            ← email
telefono         ← telefono
indirizzo        ← Indirizzo
cap              ← CAP
citta            ← Citt / Città
provincia        ← Prov.
settore          ← settore
note             ← Ruolo aziendale + extra
```

**`aziende_plastiche`**
```
ragione_sociale  ← Nome Azienda
nome_contatto    ← Resp. SPED.LOG.
email            ← E-mail
telefono         ← Telefono
indirizzo        ← Indirizzo
cap              ← CAP
citta            ← Citt
provincia        ← Provincia
settore          ← Descrizione
note             ← Codice Attività + Locale + Dipendenti + Fatturato (concat)
```

**`aziende_friuli`**
```
ragione_sociale  ← Azienda
settore          ← Descrizione società
citta            ← Citt
provincia        ← Prov.
telefono         ← Telefono
note             ← Note
```

**`aziende_venezia`**
```
ragione_sociale  ← Azienda
citta            ← Citt
note             ← tutto il resto
```

**`aziende_vini`**
```
ragione_sociale  ← Società
indirizzo        ← Indirizzo
telefono         ← Telefono
email            ← E-mail
settore          ← Produzione
note             ← Contatti + Note - Azioni (concat)
```

**`attivita_crm`** → output su `attivita.csv`
```
ragione_sociale  ← Azienda
data             ← Data
tipo_attivita    ← Attività
in_carico_a      ← In carico a
descrizione      ← Descrizione attività
note             ← Note
```

**`generic`** (fallback)
```
ragione_sociale  ← prima colonna
note             ← tutte le altre colonne concatenate con " | "
```

---

### Layer 4 — Deduplicazione / Merge (opzionale)

- Merge righe con stessa `ragione_sociale` + stesso `nome_contatto` + stesso `telefono`.
- Mantenere sempre `file_origine` per tracciabilità.

---

## Regole di normalizzazione

| Regola | Dettaglio |
|---|---|
| Trim | Rimuovere spazi iniziali/finali da tutti i campi |
| CAP | Normalizzare a 5 cifre (zero-pad se necessario) |
| Campi mancanti | Lasciare vuoti, non inventare valori |
| Campi extra | Concatenare in `note` con separatore ` | ` |
| Encoding | Output UTF-8 con BOM (compatibilità Excel) |
| Separatore CSV | `;` (standard europeo per Excel italiano) |

---

## CLI

```bash
# Esempio di utilizzo
node index.js --input ./pdf --output ./output

# oppure Python
python main.py --input ./pdf --output ./output
```

**Output generato:**
```
output/
  contatti.csv
  attivita.csv      # solo se trovati file formato attivita_crm
  conversion.log    # log di elaborazione
```

---

## Logging minimo richiesto

Per ogni file elaborato:
- Nome file
- Formato riconosciuto
- Numero righe estratte
- Numero righe scartate (con motivo)

Esempio:
```
[OK]  KM_C450i26030516041.pdf → aziende_plastiche → 142 righe estratte, 0 scartate
[OK]  KM_C450i26030516010.pdf → rubrica_contatti  → 87 righe estratte, 3 scartate (vuote)
[WARN] KM_C450i26030516030.pdf → generic → 12 righe (formato non riconosciuto)
```

---

## Stack consigliato

- **Linguaggio:** Node.js o Python (architettura indipendente)
- **OCR:** Google Cloud Vision / Azure Form Recognizer / AWS Textract
- **Librerie parsing (fallback text-based):** pdfplumber, Camelot, pdf.js
- **Output:** csv-writer / pandas + openpyxl

---

## Note per Jules

- I PDF possono essere **solo immagine**: non assumere che `extract_text()` restituisca contenuto.
- Il layer OCR è il prerequisito critico: senza testo strutturato, nessun parser funziona.
- Priorità implementativa: `rubrica_contatti` → `aziende_plastiche` → `aziende_friuli` → `aziende_vini` → `attivita_crm` → `generic`.
- Testare su tutti i file `KM_C450i2603051600*.pdf` forniti dal cliente.

# laya-demo

Guida rapida, console web interattiva e set di prompt preconfigurati per installare e testare in locale il decision engine **[laya](https://github.com/NandhaKishorM/laya)** sui nostri casi d'uso.

Tutto viene eseguito **100% in locale** sulla tua macchina: nessun dato viene inviato a servizi esterni.

---

## Prerequisiti

* **Python 3.10** o superiore
* Circa **3–4 GB di RAM** liberi per il reader di default da `0.8B` (oppure **12–16 GB di RAM** se selezioni il reader da `4b` dalla console web)
* Connessione internet **solo al primo avvio** per scaricare automaticamente i pesi del modello da Hugging Face (~1.7 GB per `0.8B`)

---

## Installazione e avvio rapido

1. **Clona questa repository ed entra nella cartella:**
   ```bash
   git clone https://github.com/AlessandroSimeoneENG/laya-demo.git
   cd laya-demo
   ```

2. **Crea e attiva un ambiente virtuale Python:**
   * **Linux / macOS / WSL:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
   * **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```

3. **Installa le dipendenze:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Avvia la demo (scegli una delle due modalità):**

   * **Modalità Web UI interattiva (consigliata):**
     ```bash
     streamlit run app.py
     ```
     Si aprirà automaticamente nel browser (`http://localhost:8501`). Permette di selezionare i preset da `prompts.json`, scrivere o modificare prompt e criteri JSON in tempo reale, cambiare la taglia del Reader (`0.8B` / `4b`) e monitorare dispositivo e tempi di inferenza nella barra laterale.

   * **Modalità da terminale (batch su tutti i preset):**
     ```bash
     python run_test.py
     ```

   *(Nota: la prima esecuzione richiederà qualche decina di secondi per scaricare i pesi del modello; le esecuzioni successive saranno immediate).*

---

## Come leggere l'output

Per ogni scenario di test, l'applicativo mostra l'esito delle tre tipologie di decisione supportate da `laya`:

* **`[CHOICE]`**: sceglie l'etichetta più adatta tra le opzioni disponibili.
* **`[SCORE]`**: assegna un livello intero lungo la scala ordinale definita nei criteri (da `0` al livello massimo).
* **`[NOUL]`**: restituisce un esito binario (`SÌ` / `NO`) insieme alla probabilità stimata (da `0.00` a `1.00`).

Ogni risposta è accompagnata dall'**azione consigliata** (`auto` o `review`), calcolata dal motore in base al grado di incertezza interna senza dover impostare soglie manuali:

* **`auto` (Gestione automatica):** Il modello è sicuro della risposta; il caso può essere gestito direttamente in autonomia dal sistema.
* **`review` (Revisione manuale):** Il caso è ambiguo o il modello ritiene plausibili più opzioni contemporaneamente; è consigliato l'intervento di un operatore umano (o di un modello più grande).

---

## Struttura della repository

* `README.md` — Questa guida.
* `requirements.txt` — Dipendenze Python necessarie (`laya>=0.5.0`, `streamlit>=1.35.0`).
* `prompts.json` — Lista di scenari di test preconfigurati in italiano; ogni oggetto contiene il contesto da analizzare (`"state"`) e le relative domande/criteri di valutazione (`"questions"` di tipo `choice`, `score` e `noul`).
* `app.py` — Interfaccia web Streamlit per testare prompt personalizzati, ispezionare i metadati del Reader attivo e visualizzare l'output strutturato e grezzo.
* `run_test.py` — Script CLI che inizializza `laya.Agent()`, esegue in blocco tutti gli scenari di `prompts.json` e stampa i risultati a terminale.

---

## Come fare nuovi test

Puoi sperimentare in due modi:

1. **Direttamente dal browser (`streamlit run app.py`):** seleziona *"Nuovo prompt personalizzato"* dal menu a tendina (oppure parti da un preset esistente), modifica il testo o il JSON dei criteri e clicca su **Esegui Valutazione**.
2. **Salvando nuovi scenari permanenti in `prompts.json`:** aggiungi un nuovo blocco `{ "titolo": "...", "spiegazione": "...", "state": "...", "questions": { ... } }` alla lista; sarà subito disponibile sia nella Web UI sia nello script `run_test.py`.
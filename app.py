import os
os.environ["HF_HUB_DISABLE_XET"] = "1"
os.environ["TRANSFORMERS_VERBOSITY"] = "error"

import json
import time
import streamlit as st
import laya

st.set_page_config(page_title="Laya Cyber Demo", page_icon="🛡️", layout="wide")

# --- Caricamento modello in cache (evita ricaricamenti ad ogni click) ---
@st.cache_resource(show_spinner="Caricamento motore Laya e pesi del Reader in corso...")
def load_agent(reader_size: str):
    if reader_size == "default (0.8B)":
        return laya.Agent()
    return laya.Agent(vegaml=reader_size)

def load_presets():
    if os.path.exists("prompts.json"):
        with open("prompts.json", "r", encoding="utf-8") as f:
            return json.load(f)
    return []

# --- SIDEBAR: Info tecniche sul motore e sul Reader ---
with st.sidebar:
    st.header("⚙️ Configurazione & Motore")
    
    reader_choice = st.selectbox(
        "Seleziona Reader",
        options=["default (0.8B)", "4b"],
        index=0,
        help="0.8B è veloce e leggero (~1.7 GB). 4B offre migliore ragionamento zero-shot ma richiede ~10-14 GB di RAM."
    )
    
    agent = load_agent(reader_choice)
    
    # Estrazione sicura dei metadati interni dell'agente
    vega_engine = getattr(agent, "vega", None)
    device_info = str(getattr(vega_engine, "device", "cpu")).upper()
    laya_version = getattr(laya, "__version__", "0.5+")
    
    st.divider()
    st.subheader("Dettagli Runtime")
    st.markdown(f"""
    * **Libreria Laya:** `{laya_version}`
    * **Engine:** `vegaml` (Single-pass)
    * **Reader attivo:** `{reader_choice}`
    * **Dispositivo:** `{device_info}`
    * **Esecuzione:** `100% Locale`
    """)
    
    if "last_latency" in st.session_state:
        st.metric("Ultima inferenza", f"{st.session_state['last_latency']:.2f} s")

# --- AREA PRINCIPALE ---
st.title("🛡️ Laya Decision Engine")
st.caption("Testa in locale classificazioni (`choice`), scale ordinali (`score`) e verifiche binarie (`noul`) con routing automatico `auto` / `review`.")

presets = load_presets()
preset_titles = [p.get("titolo", f"Caso {i+1}") for i, p in enumerate(presets)]
preset_titles.append("✏️ Nuovo prompt personalizzato")

selected_option = st.selectbox("1. Seleziona un esempio da prompts.json o creane uno nuovo:", preset_titles)

# Popola i campi in base alla selezione
if selected_option != "✏️ Nuovo prompt personalizzato":
    idx = preset_titles.index(selected_option)
    current_preset = presets[idx]
    if current_preset.get("spiegazione"):
        st.info(f"**Note didattiche:** {current_preset['spiegazione']}")
    default_state = current_preset["state"]
    default_questions = json.dumps(current_preset["questions"], indent=2, ensure_ascii=False)
else:
    default_state = "Asset: Server API interno esposto su VPN aziendale, versione OpenSSL obsoleta."
    default_questions = json.dumps({
        "rischio_esposizione": {
            "type": "choice",
            "instructions": "Valuta il livello di rischio dell'asset",
            "criteria": {
                "alto": "Vulnerabilità critica o esposizione diretta di dati sensibili",
                "medio": "Rischio moderato mitigato da controlli di rete",
                "basso": "Impatto trascurabile"
            }
        },
        "richiede_patch_urgente": {
            "type": "noul",
            "instructions": "È necessario pianificare un aggiornamento di sicurezza urgente?"
        }
    }, indent=2, ensure_ascii=False)

col_input, col_output = st.columns([1.1, 1], gap="large")

with col_input:
    st.subheader("2. Input & Criteri")
    state_input = st.text_area(
        "Contesto da analizzare (state)",
        value=default_state,
        height=130
    )
    questions_input = st.text_area(
        "Domande e criteri (JSON)",
        value=default_questions,
        height=320
    )
    run_btn = st.button("🚀 Esegui Valutazione", type="primary", use_container_width=True)

with col_output:
    st.subheader("3. Decisioni del Modello")
    
    if run_btn:
        try:
            parsed_questions = json.loads(questions_input)
        except json.JSONDecodeError as e:
            st.error(f"Errore di sintassi nel JSON delle domande: {e}")
            st.stop()
            
        if not state_input.strip():
            st.warning("Inserisci un testo nel campo 'state' prima di eseguire.")
            st.stop()

        with st.spinner("Analisi in corso..."):
            t0 = time.perf_counter()
            out = agent.predict(state_input, parsed_questions)
            st.session_state["last_latency"] = time.perf_counter() - t0

        for q_name, ans in out["answers"].items():
            q_info = parsed_questions.get(q_name, {})
            q_type = q_info.get("type", "unknown")
            route = ans.get("route", "n/a")
            
            # Formattazione valore
            if q_type == "choice":
                valore = f"**{ans['choice']}**"
            elif q_type == "score":
                max_score = len(q_info.get("criteria", [])) - 1
                valore = f"**{int(ans['score'])} / {max_score}**" if max_score > 0 else f"**{ans['score']}**"
            else:  # noul
                prob = ans.get("noul", 0)
                esito = "SÌ" if prob >= 0.5 else "NO"
                valore = f"**{esito}** (probabilità: `{prob:.2f}`)"

            # Card risultato con badge auto/review
            with st.container(border=True):
                c1, c2 = st.columns([3, 1])
                with c1:
                    st.markdown(f"`{q_type.upper()}` **{q_name}**")
                    st.markdown(f"Risposta: {valore}")
                with c2:
                    if route == "auto":
                        st.success("AUTO", icon="✅")
                    elif route == "review":
                        st.warning("REVIEW", icon="⚠️")
                    else:
                        st.info(route.upper())

        with st.expander("🔍 Visualizza risposta JSON grezza (`agent.predict`)"):
            st.json(out)
    else:
        st.info("Seleziona o modifica un prompt a sinistra e clicca su **Esegui Valutazione**.")
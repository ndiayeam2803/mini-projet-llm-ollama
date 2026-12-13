"""Interface Streamlit de l'assistant conversationnel basé sur Ollama."""
import uuid

import streamlit as st

from config import (
    DB_PATH,
    DEFAULT_MODEL,
    DEFAULT_SYSTEM_PROMPT,
    DEFAULT_TEMPERATURE,
)
from llm import OllamaError, chat_stream, list_models
from utils.history import (
    add_message,
    export_txt,
    new_history,
    save_conversation,
    visible_messages,
)

st.set_page_config(page_title="Assistant LLM local", page_icon="🤖")
st.title("🤖 Assistant conversationnel local")
st.caption("Propulsé par Ollama et Streamlit")


def reset_conversation():
    st.session_state.history = new_history(st.session_state.system_prompt)
    st.session_state.conversation_id = str(uuid.uuid4())
    st.session_state.stats = {"questions": 0, "tokens": 0, "duree": 0.0}


# --- Initialisation de l'état ---
if "system_prompt" not in st.session_state:
    st.session_state.system_prompt = DEFAULT_SYSTEM_PROMPT
if "history" not in st.session_state:
    reset_conversation()

# --- Barre latérale ---
with st.sidebar:
    st.header("⚙️ Paramètres")

    try:
        models = list_models()
    except OllamaError as e:
        models = []
        st.error(str(e))

    if models:
        index = models.index(DEFAULT_MODEL) if DEFAULT_MODEL in models else 0
        model = st.selectbox("Modèle", models, index=index)
    else:
        model = None
        st.warning("Aucun modèle disponible. Lancez par exemple : `ollama pull llama3.2`")

    temperature = st.slider("Température", 0.0, 1.5, DEFAULT_TEMPERATURE, 0.1)

    system_prompt = st.text_area("Prompt système", st.session_state.system_prompt, height=150)
    if system_prompt != st.session_state.system_prompt:
        st.session_state.system_prompt = system_prompt
        # Met à jour le prompt système de la conversation en cours
        st.session_state.history[0] = {"role": "system", "content": system_prompt}

    if st.button("🗑️ Nouvelle conversation", use_container_width=True):
        reset_conversation()
        st.rerun()

    st.divider()
    st.subheader("💾 Export / sauvegarde")
    if visible_messages(st.session_state.history):
        st.download_button(
            "Exporter en TXT",
            export_txt(st.session_state.history, model or "?"),
            file_name="conversation.txt",
            use_container_width=True,
        )
        if st.button("Sauvegarder dans SQLite", use_container_width=True):
            n = save_conversation(
                DB_PATH, st.session_state.conversation_id, model or "?", st.session_state.history
            )
            st.success(f"{n} messages sauvegardés dans {DB_PATH}")

    st.divider()
    s = st.session_state.stats
    st.subheader("📊 Statistiques")
    st.write(f"Questions posées : **{s['questions']}**")
    st.write(f"Tokens générés : **{s['tokens']}**")
    st.write(f"Temps de génération cumulé : **{s['duree']:.1f} s**")

# --- Affichage de l'historique ---
for msg in visible_messages(st.session_state.history):
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- Saisie et génération ---
if prompt := st.chat_input("Posez votre question...", disabled=model is None):
    add_message(st.session_state.history, "user", prompt)
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response, stats = "", None
        try:
            for chunk, final_stats in chat_stream(model, st.session_state.history, temperature):
                full_response += chunk
                placeholder.markdown(full_response + "▌")
                if final_stats:
                    stats = final_stats
            placeholder.markdown(full_response)
            add_message(st.session_state.history, "assistant", full_response)
            if stats:
                st.caption(f"{stats['tokens']} tokens • {stats['tokens_par_s']} tokens/s")
                st.session_state.stats["questions"] += 1
                st.session_state.stats["tokens"] += stats["tokens"]
                st.session_state.stats["duree"] += stats["duree_totale_s"]
        except OllamaError as e:
            placeholder.empty()
            st.error(str(e))
            # On retire la question restée sans réponse pour garder un historique cohérent
            st.session_state.history.pop()

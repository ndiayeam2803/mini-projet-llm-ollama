# 🤖 Assistant conversationnel intelligent (LLM + Ollama)

Mini-projet Python : un assistant conversationnel qui utilise un modèle de langage
**local** exécuté avec [Ollama](https://ollama.com), avec une interface **Streamlit**.

## Fonctionnalités

- Dialogue avec un LLM local via l'API HTTP d'Ollama
- Historique de la conversation (conservé pendant la session)
- Affichage sous forme de chat
- Réinitialisation / nouvelle conversation
- Choix du modèle parmi ceux installés
- Prompt système modifiable
- Gestion des erreurs (Ollama éteint, modèle absent, délai dépassé)
- **Bonus** : streaming, température réglable, export TXT, sauvegarde SQLite, statistiques

## Structure du projet

```
mini-projet-llm-ollama/
├── app.py            # Interface Streamlit
├── llm.py            # Communication avec l'API Ollama
├── config.py         # Paramètres (URL, modèle par défaut, prompt système)
├── requirements.txt
├── README.md
├── .gitignore
├── utils/
│   ├── __init__.py
│   └── history.py    # Historique, export TXT, SQLite
└── screenshots/
    └── interface.png
```

## Installation

1. **Installer Ollama** : <https://ollama.com/download>
2. **Télécharger un modèle** :
   ```bash
   ollama pull llama3.2
   ```
3. **Tester dans le terminal** :
   ```bash
   ollama run llama3.2
   ```
4. **Cloner le dépôt et installer les dépendances** :
   ```bash
   git clone https://github.com/<votre-compte>/mini-projet-llm-ollama.git
   cd mini-projet-llm-ollama
   python -m venv .venv
   source .venv/bin/activate      # Windows : .venv\Scripts\activate
   pip install -r requirements.txt
   ```

## Exécution

Vérifiez qu'Ollama tourne (`ollama serve`, ou l'application Ollama ouverte), puis :

```bash
streamlit run app.py
```

L'application s'ouvre sur <http://localhost:8501>.

## Captures d'écran

![Interface](screenshots/interface.png)

## Présentation du modèle utilisé

> À compléter avec vos propres essais (`ollama show llama3.2`).

| Caractéristique | Valeur |
|---|---|
| Modèle | Llama 3.2 (Meta) |
| Taille | 3B paramètres (~2 Go, quantification Q4_K_M) |
| Architecture | Transformer (décodeur uniquement) |
| Fenêtre de contexte | 128k tokens (selon la configuration) |
| Langues | Multilingue (dont le français) |
| Points forts | Léger, rapide sur CPU, bon pour le dialogue |
| Limites | Peut halluciner ; raisonnement limité vs gros modèles |

## Architecture technique

- `llm.py` envoie les messages à `POST /api/chat` et lit la réponse en streaming (NDJSON).
- `utils/history.py` gère la liste de messages `{role, content}` envoyée à chaque requête,
  ce qui donne au modèle la mémoire de la conversation.
- `app.py` stocke l'état dans `st.session_state` et affiche le chat.

## Auteur

Votre nom — Mini-projet Python LLM et Ollama

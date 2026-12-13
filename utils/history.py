"""Gestion de l'historique : création, export TXT et sauvegarde SQLite."""
import sqlite3
from datetime import datetime


def new_history(system_prompt: str) -> list[dict]:
    """Crée un historique neuf contenant uniquement le prompt système."""
    return [{"role": "system", "content": system_prompt}]


def add_message(history: list[dict], role: str, content: str) -> None:
    history.append({"role": role, "content": content})


def visible_messages(history: list[dict]) -> list[dict]:
    """Messages à afficher (sans le prompt système)."""
    return [m for m in history if m["role"] != "system"]


def export_txt(history: list[dict], model: str) -> str:
    """Exporte la conversation au format texte."""
    lines = [f"Conversation exportée le {datetime.now():%d/%m/%Y %H:%M} — modèle : {model}", ""]
    for m in visible_messages(history):
        who = "Utilisateur" if m["role"] == "user" else "Assistant"
        lines.append(f"[{who}]\n{m['content']}\n")
    return "\n".join(lines)


def _connect(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id TEXT NOT NULL,
            model TEXT,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )"""
    )
    return conn


def save_conversation(db_path: str, conversation_id: str, model: str, history: list[dict]) -> int:
    """Sauvegarde (en remplaçant) la conversation dans SQLite. Retourne le nb de messages."""
    msgs = visible_messages(history)
    with _connect(db_path) as conn:
        conn.execute("DELETE FROM messages WHERE conversation_id = ?", (conversation_id,))
        now = datetime.now().isoformat(timespec="seconds")
        conn.executemany(
            "INSERT INTO messages (conversation_id, model, role, content, created_at) VALUES (?,?,?,?,?)",
            [(conversation_id, model, m["role"], m["content"], now) for m in msgs],
        )
    return len(msgs)

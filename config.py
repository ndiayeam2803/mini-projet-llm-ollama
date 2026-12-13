"""Configuration centrale de l'application."""

OLLAMA_URL = "http://localhost:11434"
DEFAULT_MODEL = "llama3.2"
REQUEST_TIMEOUT = 120  # secondes

DEFAULT_SYSTEM_PROMPT = (
    "Tu es un assistant conversationnel utile, clair et concis. "
    "Tu réponds dans la langue de l'utilisateur et tu admets quand tu ne sais pas."
)

DEFAULT_TEMPERATURE = 0.7
DB_PATH = "conversations.db"

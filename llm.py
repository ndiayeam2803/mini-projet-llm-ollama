"""Communication avec Ollama via son API HTTP."""
import json
import requests

from config import OLLAMA_URL, REQUEST_TIMEOUT


class OllamaError(Exception):
    """Erreur de communication avec le serveur Ollama."""


def list_models() -> list[str]:
    """Retourne la liste des modèles installés localement."""
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=10)
        r.raise_for_status()
        return [m["name"] for m in r.json().get("models", [])]
    except requests.exceptions.ConnectionError:
        raise OllamaError(
            "Impossible de se connecter à Ollama. Vérifiez qu'il est lancé (`ollama serve`)."
        )
    except requests.exceptions.Timeout:
        raise OllamaError("Ollama ne répond pas (délai dépassé).")
    except requests.exceptions.RequestException as e:
        raise OllamaError(f"Erreur lors de la récupération des modèles : {e}")


def model_info(model: str) -> dict:
    """Retourne les caractéristiques d'un modèle (/api/show)."""
    try:
        r = requests.post(f"{OLLAMA_URL}/api/show", json={"model": model}, timeout=10)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.RequestException as e:
        raise OllamaError(f"Impossible de récupérer les infos du modèle : {e}")


def chat_stream(model: str, messages: list[dict], temperature: float = 0.7):
    """Envoie la conversation au modèle et génère la réponse morceau par morceau.

    Yield des tuples (texte, stats). `stats` vaut None tant que la réponse n'est
    pas terminée, puis un dict de statistiques sur le dernier message.
    """
    payload = {
        "model": model,
        "messages": messages,
        "stream": True,
        "options": {"temperature": temperature},
    }
    try:
        with requests.post(
            f"{OLLAMA_URL}/api/chat", json=payload, stream=True, timeout=REQUEST_TIMEOUT
        ) as r:
            if r.status_code == 404:
                raise OllamaError(
                    f"Modèle « {model} » introuvable. Installez-le avec `ollama pull {model}`."
                )
            r.raise_for_status()
            for line in r.iter_lines():
                if not line:
                    continue
                data = json.loads(line)
                if "error" in data:
                    raise OllamaError(data["error"])
                text = data.get("message", {}).get("content", "")
                if data.get("done"):
                    eval_count = data.get("eval_count", 0)
                    eval_dur = data.get("eval_duration", 0) / 1e9
                    stats = {
                        "tokens": eval_count,
                        "duree_totale_s": round(data.get("total_duration", 0) / 1e9, 2),
                        "tokens_par_s": round(eval_count / eval_dur, 1) if eval_dur else 0,
                    }
                    yield text, stats
                else:
                    yield text, None
    except requests.exceptions.ConnectionError:
        raise OllamaError("Connexion à Ollama impossible. Est-il bien lancé ?")
    except requests.exceptions.Timeout:
        raise OllamaError("Délai dépassé : le modèle met trop de temps à répondre.")
    except requests.exceptions.RequestException as e:
        raise OllamaError(f"Erreur de communication avec Ollama : {e}")

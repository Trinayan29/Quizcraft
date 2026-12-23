import json
from pathlib import Path

from models import Deck

BASE_DIR = Path(__file__).parent
DECKS_FILE = BASE_DIR / "decks.json"
PROGRESS_FILE = BASE_DIR / "progress.json"


def load_decks(path=DECKS_FILE):
    """Read decks.json and return a list of Deck objects."""
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    return [Deck.from_dict(item) for item in data["decks"]]


def load_progress(path=PROGRESS_FILE):
    """Return all saved progress. A missing file means no progress yet."""
    try:
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}


def save_progress(progress, path=PROGRESS_FILE):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(progress, file, indent=2)


def ensure_progress_file(path=PROGRESS_FILE):
    """Create an empty progress.json if it does not exist yet."""
    if not Path(path).exists():
        save_progress({}, path)


def player_key(name):
    """Players are stored by name, ignoring capitals and extra spaces."""
    return name.strip().lower()


def save_result(player, result, path=PROGRESS_FILE):
    """Add one result to this player's history."""
    progress = load_progress(path)
    progress.setdefault(player_key(player), []).append(result)
    save_progress(progress, path)


def get_stats(player, path=PROGRESS_FILE):
    """Return {deck name: {attempts, best_score, total}} for a player."""
    results = load_progress(path).get(player_key(player), [])
    stats = {}
    for result in results:
        entry = stats.get(result["deck"])
        if entry is None:
            stats[result["deck"]] = {
                "attempts": 1,
                "best_score": result["score"],
                "total": result["total"],
            }
            continue
        entry["attempts"] += 1
        new_ratio = result["score"] / max(result["total"], 1)
        best_ratio = entry["best_score"] / max(entry["total"], 1)
        if new_ratio > best_ratio:
            entry["best_score"] = result["score"]
            entry["total"] = result["total"]
    return stats


def get_last_wrong(player, deck_name, path=PROGRESS_FILE):
    """Return the texts of the questions missed in the last round of a deck."""
    results = load_progress(path).get(player_key(player), [])
    for result in reversed(results):
        if result["deck"] == deck_name:
            return result.get("wrong", [])
    return []



def add_deck(deck, path=DECKS_FILE):
    """Append a deck to decks.json so it can be played offline."""
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    questions = [
        {"text": q.text, "answer": q.answer, "choices": q.choices}
        for q in deck.questions
    ]
    data["decks"].append({"name": deck.name, "questions": questions})
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

import hashlib
import json
import os
import re
import random
import sys
from collections import deque
from datetime import datetime, timedelta
from pathlib import Path


def clear_screen():
    """Czyści konsolę (Windows)."""
    os.system("cls")


def get_key():
    """Czyta pojedynczy klawisz bez zatwierdzania Enterem (Windows)."""
    import msvcrt
    return msvcrt.getch().decode("utf-8", errors="ignore").lower()


def card_id(question, answer):
    """Generuje stabilny identyfikator fiszki."""
    text = f"{question.strip()}||{answer.strip()}"
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def load_progress(path):
    """Wczytuje postęp nauki (data i streak dla każdej fiszki)."""
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}

    # Migracja ze starego formatu (sam string z datą)
    migrated = {}
    for cid, value in data.items():
        if isinstance(value, str):
            migrated[cid] = {"next": value, "streak": 0}
        else:
            migrated[cid] = value
    return migrated


def save_progress(path, progress):
    """Zapisuje postęp nauki."""
    path.write_text(json.dumps(progress, indent=2, ensure_ascii=False), encoding="utf-8")


def prune_orphaned_progress(progress, cards):
    """Usuwa wpisy postępu, których fiszki już nie ma w notatkach."""
    valid_ids = {card_id(q, a) for q, a in cards}
    orphaned = [cid for cid in progress if cid not in valid_ids]
    for cid in orphaned:
        del progress[cid]
    if orphaned:
        print(f"Usunięto {len(orphaned)} osieroconego wpisu z postępu.")
    return len(orphaned)


def get_due_cards(cards, progress):
    """Zwraca fiszki, których termin powtórzenia <= teraz."""
    now = datetime.now()
    due = []
    for question, answer in cards:
        cid = card_id(question, answer)
        entry = progress.get(cid)
        if entry is None:
            due.append((question, answer))
        else:
            next_due = entry.get("next", "1970-01-01")
            try:
                next_dt = datetime.fromisoformat(next_due)
            except (ValueError, TypeError):
                next_dt = now
            if next_dt <= now:
                due.append((question, answer))
    return due


def parse_notatki(path):
    """Parsuje notatki.md na listę fiszek (pytanie, odpowiedź)."""
    cards = []
    text = Path(path).read_text(encoding="utf-8")

    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue

        # Usuń markdown list prefix i backticks
        line = re.sub(r"^[-*]\s+", "", line)
        line = line.strip("`")

        # Szukamy pary "termin - definicja" (zwykłe lub półpauza)
        if " - " in line:
            q, a = line.split(" - ", 1)
            cards.append((q.strip(), a.strip()))
        elif " – " in line:
            q, a = line.split(" – ", 1)
            cards.append((q.strip(), a.strip()))

    return cards


def main():
    source_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("notatki.md")
    if not source_path.exists():
        print(f"Nie znaleziono pliku {source_path}")
        sys.exit(1)

    cards = parse_notatki(source_path)
    if not cards:
        print("Brak fiszek do nauki.")
        sys.exit(0)

    progress_path = source_path.parent / f"progress_{source_path.stem}.json"
    # Zachowaj zgodność ze starym progress.json dla domyślnych notatek
    if source_path.name == "notatki.md" and not progress_path.exists() and Path("progress.json").exists():
        progress = load_progress(Path("progress.json"))
    else:
        progress = load_progress(progress_path)

    due_cards = get_due_cards(cards, progress)
    if not due_cards:
        prune_orphaned_progress(progress, cards)
        save_progress(progress_path, progress)
        print("Brak fiszek do powtórzenia na dziś. Do zobaczenia!")
        sys.exit(0)

    random.shuffle(due_cards)
    queue = deque(due_cards)

    print(f"Do powtórzenia dzisiaj: {len(queue)} fiszek. Naciśnij dowolny klawisz, aby rozpocząć.")
    if get_key() == "q":
        prune_orphaned_progress(progress, cards)
        save_progress(progress_path, progress)
        print("Do zobaczenia!")
        return

    while queue:
        question, answer = queue.popleft()
        clear_screen()

        if random.choice([True, False]):
            front, back = question, answer
            label_front, label_back = "Pytanie", "Odpowiedź"
        else:
            front, back = answer, question
            label_front, label_back = "Odpowiedź", "Pytanie"

        print(f"{label_front}: {front}")
        if get_key() == "q":
            break

        print(f"\n{label_back}: {back}\n\n")
        print("Ocena: 1 = nie umiem, 2 = umiem, q = wyjście")

        cid = card_id(question, answer)
        now = datetime.now()
        entry = progress.get(cid, {"next": str(now), "streak": 0})
        streak = entry.get("streak", 0)

        # Poziomy odległości czasowych w godzinach (od razu, 1h, 2h, 4h, 8h, 16h, 32h, 64h, 128h, 256h, 512h, 1024h, 2048h)
        INTERVALS = [0, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048]

        while True:
            rating = get_key()
            if rating == "q":
                prune_orphaned_progress(progress, cards)
                save_progress(progress_path, progress)
                print("Do zobaczenia!")
                return
            if rating == "1":
                new_streak = 0
                hours = INTERVALS[new_streak]
                queue.append((question, answer))
                progress[cid] = {"next": str(now + timedelta(hours=hours)), "streak": new_streak, "question": question}
                break
            if rating == "2":
                new_streak = min(streak + 1, len(INTERVALS) - 1)
                hours = INTERVALS[new_streak]
                progress[cid] = {"next": str(now + timedelta(hours=hours)), "streak": new_streak, "question": question}
                break

        save_progress(progress_path, progress)

    prune_orphaned_progress(progress, cards)
    save_progress(progress_path, progress)
    print("Do zobaczenia!")


if __name__ == "__main__":
    main()

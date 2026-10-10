import hashlib
import html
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


def humanize_duration(td):
    """Zwraca czytelny opis pozostałego czasu w języku polskim."""
    total_seconds = int(td.total_seconds())
    if total_seconds <= 0:
        return "teraz"
    days = total_seconds // 86400
    hours = (total_seconds % 86400) // 3600
    minutes = (total_seconds % 3600) // 60
    parts = []
    if days == 1:
        parts.append("1 dzień")
    elif days:
        parts.append(f"{days} dni")
    if hours == 1:
        parts.append("1 godzinę")
    elif hours in (2, 3, 4):
        parts.append(f"{hours} godziny")
    elif hours:
        parts.append(f"{hours} godzin")
    if minutes == 1:
        parts.append("1 minutę")
    elif minutes in (2, 3, 4):
        parts.append(f"{minutes} minuty")
    elif minutes:
        parts.append(f"{minutes} minut")
    if not parts:
        return "mniej niż minutę"
    return " ".join(parts)


def inline_to_html(text):
    parts = re.split(r"(`[^`]+`)", text)
    for i in range(len(parts)):
        if i % 2 == 1:
            code = parts[i][1:-1]
            parts[i] = f"<code>{html.escape(code)}</code>"
        else:
            s = html.escape(parts[i])
            s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
            parts[i] = s
    return "".join(parts)


def md_to_html(text):
    def close_list(out, in_list):
        if not in_list[0]:
            return
        if out and out[-1].startswith("<li") and not out[-1].endswith("</li>"):
            out.append("</li>")
        out.append("</ul>")
        in_list[0] = False

    out = []
    in_list = [False]
    in_code = False

    for raw in text.splitlines():
        stripped = raw.strip()
        if stripped.startswith("```"):
            close_list(out, in_list)
            if in_code:
                out.append("</code></pre>")
                in_code = False
            else:
                out.append("<pre><code>")
                in_code = True
            continue
        if in_code:
            out.append(html.escape(raw))
            continue
        if not stripped:
            close_list(out, in_list)
            continue
        if stripped == "---":
            close_list(out, in_list)
            out.append("<hr>")
            continue
        heading = re.match(r"^(#{1,6})\s+(.*)", raw)
        if heading:
            close_list(out, in_list)
            level = len(heading.group(1))
            out.append(f"<h{level}>{inline_to_html(heading.group(2))}</h{level}>")
            continue
        item = re.match(r"^\s*[-*]\s+(.*)", raw)
        if item:
            if not in_list[0]:
                out.append("<ul>")
                in_list[0] = True
            if out and out[-1].startswith("<li") and not out[-1].endswith("</li>"):
                out.append("</li>")
            out.append(f"<li>{inline_to_html(item.group(1))}")
            continue
        close_list(out, in_list)
        out.append(f"<p>{inline_to_html(raw)}</p>")

    close_list(out, in_list)
    return "\n".join(out)


def generate_html(source_path):
    text = Path(source_path).read_text(encoding="utf-8")
    body = md_to_html(text)
    title = html.escape(Path(source_path).stem)
    html_doc = f"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>
body {{ font-family: Arial, sans-serif; max-width: 900px; margin: 2em auto; padding: 1em; color: #222; background: #fff; line-height: 1.6; }}
h1,h2,h3,h4 {{ color: #2c3e50; }}
ul {{ margin: 0.5em 0; padding-left: 1.5em; }}
li {{ margin: 0.25em 0; }}
code {{ background: #f4f4f4; padding: 0.1em 0.3em; border-radius: 3px; }}
pre {{ background: #f4f4f4; padding: 1em; border-radius: 5px; overflow-x: auto; }}
pre code {{ background: transparent; padding: 0; }}
hr {{ border: none; border-top: 1px solid #ccc; margin: 2em 0; }}
</style>
</head>
<body>
{body}
</body>
</html>"""
    output_path = Path(source_path).with_suffix(".html")
    output_path.write_text(html_doc, encoding="utf-8")
    print(f"Wygenerowano: {output_path}")


def show_stats(source_path):
    """Wyświetla proste statystyki nauki: etap, postęp, pozostała praca."""
    cards = parse_notatki(source_path)
    progress_path = source_path.parent / f"progress_{source_path.stem}.json"
    if source_path.name == "notatki.md" and not progress_path.exists() and Path("progress.json").exists():
        progress = load_progress(Path("progress.json"))
    else:
        progress = load_progress(progress_path)

    due_cards = get_due_cards(cards, progress)

    # Próg, przy którym uznajemy fiszkę za opanowaną (kolejne powtórki co 8+ h)
    MASTERED_STREAK = 5
    mastered = 0
    in_progress = 0
    not_started = 0
    remaining_to_master = 0
    for question, answer in cards:
        cid = card_id(question, answer)
        entry = progress.get(cid)
        if not entry:
            not_started += 1
            remaining_to_master += MASTERED_STREAK
        else:
            s = entry.get("streak", 0)
            if s >= MASTERED_STREAK:
                mastered += 1
            else:
                in_progress += 1
                remaining_to_master += MASTERED_STREAK - s

    total = len(cards)

    total_reviews = 0
    known_reviews = 0
    for entry in progress.values():
        for h in entry.get("history", []):
            total_reviews += 1
            if h.get("rating") == "2":
                known_reviews += 1
    accuracy = (known_reviews / total_reviews * 100) if total_reviews else 0

    if total == 0:
        stage = "Brak fiszek"
    elif mastered == 0:
        stage = "Początek nauki"
    elif mastered / total < 0.25:
        stage = "Wczesny etap"
    elif mastered / total < 0.5:
        stage = "W trakcie nauki"
    elif mastered / total < 0.75:
        stage = "Zaawansowany"
    else:
        stage = "Ostatnie szlify"

    now = datetime.now()
    future_due = []
    for question, answer in cards:
        cid = card_id(question, answer)
        entry = progress.get(cid)
        if entry:
            next_due = entry.get("next", "1970-01-01")
            try:
                next_dt = datetime.fromisoformat(next_due)
            except (ValueError, TypeError):
                next_dt = now
            if next_dt > now:
                future_due.append(next_dt)

    due_now = len(due_cards)
    future_sorted = sorted(future_due)

    if not cards:
        next_session = "brak fiszek"
    elif due_now >= 5:
        next_session = "teraz"
    elif due_now + len(future_sorted) < 5:
        if future_sorted:
            last_due = future_sorted[-1]
            until = last_due - now
            next_session = f"{last_due.strftime('%Y-%m-%d %H:%M')} (za {humanize_duration(until)})"
        else:
            next_session = "teraz"
    else:
        needed = 5 - due_now
        target_due = future_sorted[needed - 1]
        until = target_due - now
        next_session = f"{target_due.strftime('%Y-%m-%d %H:%M')} (za {humanize_duration(until)})"

    print(f"\nStatystyki dla: {source_path}")
    print(f"\nEtap nauki: {stage}")
    if total:
        print(f"  Opanowane:       {mastered}/{total} ({mastered / total * 100:.0f}%)")
        print(f"  W trakcie nauki: {in_progress}/{total} ({in_progress / total * 100:.0f}%)")
        print(f"  Niezaczęte:      {not_started}/{total} ({not_started / total * 100:.0f}%)")
    else:
        print("  Brak fiszek w notatkach.")

    print("\nDo zrobienia:")
    print(f"  Do powtórzenia teraz:                    {due_now}")
    print(f"  Szacowane powtórki do opanowania wszystkiego: {remaining_to_master}")
    print(f"  Następna sesja (5 fiszek):               {next_session}")

    if total_reviews:
        print(f"\nSkuteczność ogólna: {known_reviews}/{total_reviews} ({accuracy:.0f}%)")
    print()


def parse_notatki(path):
    """Parsuje notatki.md na listę fiszek (pytanie, odpowiedź)."""
    cards = []
    text = Path(path).read_text(encoding="utf-8")
    in_code = False

    for raw_line in text.splitlines():
        stripped = raw_line.strip()

        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not stripped or stripped.startswith("#"):
            continue

        # Główna pozycja listy: - **Termin** — Definicja
        if raw_line.startswith("- ") or raw_line.startswith("* "):
            content = re.sub(r"^[-*]\s+", "", raw_line).strip()
            # Format: **Termin** —/–/-/:/. Definicja
            match = re.match(r"\*\*(.+?)\*\*\s*([—–\-:.])\s*(.*)", content)
            if match:
                term = match.group(1).strip()
                definition = match.group(3).strip()
                if term and definition:
                    cards.append((term, definition))
                continue
            # Stary format: Termin - Definicja
            if " - " in content or " – " in content:
                for sep in (" - ", " – "):
                    if sep in content:
                        q, a = content.split(sep, 1)
                        if q.strip() and a.strip():
                            cards.append((q.strip(), a.strip()))
                        break

    return cards


def exit_with_stats(source_path, progress, cards, progress_path, message="Do zobaczenia!"):
    """Kończy sesję, zapisuje postęp i wyświetla statystyki."""
    prune_orphaned_progress(progress, cards)
    save_progress(progress_path, progress)
    show_stats(source_path)
    print(message)


def main():
    stats_mode = "--stats" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--stats"]
    source_path = Path(args[0]) if args else Path("notatki.md")
    if stats_mode:
        show_stats(source_path)
        return
    if not source_path.exists():
        print(f"Nie znaleziono pliku {source_path}")
        sys.exit(1)

    cards = parse_notatki(source_path)
    generate_html(source_path)
    if not cards:
        print("Brak fiszek do nauki.")
        show_stats(source_path)
        return

    progress_path = source_path.parent / f"progress_{source_path.stem}.json"
    # Zachowaj zgodność ze starym progress.json dla domyślnych notatek
    if source_path.name == "notatki.md" and not progress_path.exists() and Path("progress.json").exists():
        progress = load_progress(Path("progress.json"))
    else:
        progress = load_progress(progress_path)

    due_cards = get_due_cards(cards, progress)
    if not due_cards:
        print("Brak fiszek do powtórzenia na teraz.")
        exit_with_stats(source_path, progress, cards, progress_path)
        return

    random.shuffle(due_cards)
    queue = deque(due_cards)

    print(f"Do powtórzenia dzisiaj: {len(queue)} fiszek. Naciśnij dowolny klawisz, aby rozpocząć.")
    if get_key() == "q":
        exit_with_stats(source_path, progress, cards, progress_path)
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
            exit_with_stats(source_path, progress, cards, progress_path)
            return

        print(f"\n{label_back}: {back}\n\n")
        print("Ocena: 1 = nie umiem, 2 = umiem, q = wyjście")

        cid = card_id(question, answer)
        now = datetime.now()
        entry = progress.get(cid, {"next": str(now), "streak": 0, "history": []})
        streak = entry.get("streak", 0)
        history = entry.get("history", [])

        # Poziomy odległości czasowych w godzinach (od razu, 1h, 2h, 4h, 8h, 16h, 32h, 64h, 128h, 256h, 512h, 1024h, 2048h)
        INTERVALS = [0, 0.5, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024]

        while True:
            rating = get_key()
            if rating == "q":
                exit_with_stats(source_path, progress, cards, progress_path)
                return
            if rating == "1":
                new_streak = 0
                hours = INTERVALS[new_streak]
                queue.append((question, answer))
                history.append({"time": str(now), "rating": rating, "streak_before": streak})
                progress[cid] = {"next": str(now + timedelta(hours=hours)), "streak": new_streak, "question": question, "history": history}
                break
            if rating == "2":
                new_streak = min(streak + 1, len(INTERVALS) - 1)
                hours = INTERVALS[new_streak]
                history.append({"time": str(now), "rating": rating, "streak_before": streak})
                progress[cid] = {"next": str(now + timedelta(hours=hours)), "streak": new_streak, "question": question, "history": history}
                break

        save_progress(progress_path, progress)

    exit_with_stats(source_path, progress, cards, progress_path)
    return


if __name__ == "__main__":
    main()

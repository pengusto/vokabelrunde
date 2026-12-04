import argparse
import difflib
import json
import os
import random
import sys
from pathlib import Path


THRESHOLD = 0.9
VOCABULARY_FILE = Path(__file__).with_name("vocabulary.json")
RESET = "\033[0m"


def load_vocabulary(filename=VOCABULARY_FILE):
    try:
        with open(filename, encoding="utf-8") as file:
            return json.load(file)
    except (OSError, ValueError) as error:
        print(f"Could not load vocabulary: {error}", file=sys.stderr)
        return []


vocab = load_vocabulary()


def paint(text, code):
    if sys.stdout.isatty() and not os.getenv("NO_COLOR") and os.getenv("TERM") != "dumb":
        return f"\033[{code}m{text}{RESET}"
    return text


def print_intro():
    print(paint("VOKABELRUNDE", "1;96") + paint("  /  EN → DE", "90"))
    print("Translate each word. Missed cards come back once if you choose to retry.")
    print()


def print_vocabulary():
    print("Here are all the available vocabulary words:")
    for entry in vocab:
        emoji = entry.get("emoji", "")
        print(f"{entry['english']} {emoji}  ->  {entry['german']}")
    print()


def choose_words(num=10):
    if len(vocab) < num:
        print(f"Only {len(vocab)} cards available. Using the full deck.")
    return random.sample(vocab, min(num, len(vocab)))


def verify_translation(user_input, correct_word):
    similarity = difflib.SequenceMatcher(
        None, user_input.strip().lower(), correct_word.lower()
    ).ratio()
    return similarity >= THRESHOLD


def print_results(results, *, retry=False):
    heading = "RETRY RESULTS" if retry else "ROUND RESULTS"
    correct = sum(entry["correct"] for entry in results)
    print(paint(heading, "1;96"))
    print(f"Result: {correct} out of {len(results)} correct.")
    for entry in results:
        if entry["correct"]:
            status = paint("Correct", "32")
        else:
            status = paint("Incorrect", "33")
        print(f"  {entry['english']} → {entry['german']}   {status}")
    print()


def collect_answers(words, *, retry=False):
    results = []
    stage = "Retry" if retry else "Round"
    width = max(2, len(str(len(words))))
    for index, entry in enumerate(words, start=1):
        progress = f"{stage} {index:0{width}d}/{len(words):0{width}d}"
        print(f"{paint(progress, '96')}  {paint(entry['english'], '1')}")
        answer = input("  German › ").strip()
        correct = verify_translation(answer, entry["german"])
        if correct:
            print("  " + paint("✓ Correct", "32"))
        else:
            print("  " + paint("↳ Correct answer:", "33") + f" {entry['german']}")
        print()
        results.append({**entry, "input": answer, "correct": correct})
    return results


def print_round_penguin(*, missed, recovered):
    if not missed:
        face, caption, color = "(^ v ^)", "Blitzsauber!", "1;32"
    elif recovered:
        face, caption, color = "([-v-])", "Comeback des Tages.", "1;96"
    else:
        face, caption, color = "(o v o)", "Nicht ganz. Flossen hoch!", "1;33"
    # ASCII art stays legible without color and the caption fits a narrow terminal.
    print("   .---.")
    print("  " + paint(face, color))
    print(r" //(   )\\")
    print("   ^^ ^^")
    print(" " + paint(caption, color))


def run_challenge(num=10, *, offer_retry=True):
    words = choose_words(num)
    if not words:
        print("No vocabulary cards available.", file=sys.stderr)
        return 1
    results = collect_answers(words)
    print_results(results)
    missed = [entry for entry in results if not entry["correct"]]
    interactive = sys.stdin.isatty() and sys.stdout.isatty()
    recovered = False
    if missed and offer_retry and interactive:
        count = len(missed)
        label = "card" if count == 1 else "cards"
        choice = input(f"Retry {count} missed {label}? [y/N] ").strip().lower()
        if choice in {"y", "yes"}:
            print()
            random.shuffle(missed)
            retry_results = collect_answers(missed, retry=True)
            print_results(retry_results, retry=True)
            recovered = all(entry["correct"] for entry in retry_results)
    if interactive:
        print_round_penguin(missed=bool(missed), recovered=recovered)
    return 0


def positive_int(value):
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("must be a positive whole number") from None
    if number < 1:
        raise argparse.ArgumentTypeError("must be a positive whole number")
    return number


def main():
    parser = argparse.ArgumentParser(
        description="Vokabelrunde — English-to-German vocabulary practice"
    )
    parser.add_argument(
        "mode", nargs="?", default="challenge", choices=["vocab", "challenge"],
        help="show the vocabulary list or play a round (default: challenge)",
    )
    parser.add_argument(
        "--num", type=positive_int, default=10,
        help="number of words in a challenge (default: 10)",
    )
    parser.add_argument(
        "--no-retry", action="store_true", help="skip the interactive retry offer",
    )
    args = parser.parse_args()
    if args.mode == "vocab":
        print_vocabulary()
        return 0 if vocab else 1
    print_intro()
    try:
        return run_challenge(num=args.num, offer_retry=not args.no_retry)
    except KeyboardInterrupt:
        print("\nRound ended.")
        return 130
    except EOFError:
        print("\nRound ended.")
        return 0


if __name__ == "__main__":
    sys.exit(main())

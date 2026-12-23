import storage
from api import APIError, fetch_questions
from models import Deck, QuizSession


def ask_player_name():
    while True:
        name = input("Enter your name: ").strip()
        if name:
            return name
        print("Name cannot be empty.")


def choose_deck(decks):
    """Show the decks and return the chosen one, or None."""
    print("\nChoose a deck:")
    for number, deck in enumerate(decks, start=1):
        print(f"  {number}. {deck.name} ({len(deck.questions)} questions)")
    choice = input("Deck number: ").strip()
    if choice.isdigit() and 1 <= int(choice) <= len(decks):
        return decks[int(choice) - 1]
    print("Invalid deck number.")
    return None


def play(player, decks):
    deck = choose_deck(decks)
    if deck is None:
        return
    result = QuizSession(deck).run()
    percentage = result["score"] / max(result["total"], 1) * 100
    print(f"\nScore: {result['score']}/{result['total']} ({percentage:.1f}%)")
    storage.save_result(player, result)
    print("Result saved.")


def practise_mistakes(player, decks):
    deck = choose_deck(decks)
    if deck is None:
        return
    missed = storage.get_last_wrong(player, deck.name)
    questions = [q for q in deck.questions if q.text in missed]
    if not questions:
        print("No mistakes to practise for this deck. Play a round first!")
        return
    print(f"\nPractising {len(questions)} question(s) you missed last time.")
    result = QuizSession(deck, questions).run()
    print(f"\nPractice score: {result['score']}/{result['total']} "
          "(practice rounds are not saved)")


def show_stats(player, decks):
    stats = storage.get_stats(player)
    print(f"\nStats for {player}:")
    for deck in decks:
        entry = stats.get(deck.name)
        if entry is None:
            print(f"  {deck.name}: not played yet")
        else:
            print(f"  {deck.name}: {entry['attempts']} attempt(s), "
                  f"best score {entry['best_score']}/{entry['total']}")


def ask_amount():
    while True:
        choice = input("How many questions? (5-10): ").strip()
        if choice.isdigit() and 5 <= int(choice) <= 10:
            return int(choice)
        print("Please enter a number from 5 to 10.")


def ask_difficulty():
    while True:
        choice = input("Difficulty (easy/medium/hard, Enter for any): ")
        choice = choice.strip().lower()
        if choice in ("", "easy", "medium", "hard"):
            return choice or None
        print("Please type easy, medium, hard or press Enter.")

def offer_to_save(decks, questions):
    if input("Save these questions as a deck? (y/n): ").strip().lower() != "y":
        return
    used = [deck.name.lower() for deck in decks]
    while True:
        name = input("Deck name: ").strip()
        if name and name.lower() not in used:
            break
        print("Enter a name that is not empty or already used.")
    deck = Deck(name, questions)
    storage.add_deck(deck)
    decks.append(deck)
    print(f"Saved '{name}'.")
def online_quiz(player, decks):
    amount = ask_amount()
    difficulty = ask_difficulty()
    print("Fetching questions...")
    try:
        questions = fetch_questions(amount, difficulty)
    except APIError as error:
        print(f"\n{error}")
        print("Playing from your local decks instead.")
        play(player, decks)
        return
    result = QuizSession(Deck("Online quiz", questions)).run()
    print(f"\nScore: {result['score']}/{result['total']}")
    offer_to_save(decks, questions)


def main():
    try:
        decks = storage.load_decks()
    except FileNotFoundError:
        print("Could not find decks.json")
        return
    storage.ensure_progress_file()

    print("=== QuizCraft ===")
    player = ask_player_name()

    while True:
        print(f"\nMain menu ({player})")
        print("  1. Choose a deck and play")
        print("  2. Practise my mistakes")
        print("  3. View my stats")
        print("  4. Online quiz")
        print("  5. Quit")
        choice = input("Choose 1-5: ").strip()
        if choice == "1":
            play(player, decks)
        elif choice == "2":
            practise_mistakes(player, decks)
        elif choice == "3":
            show_stats(player, decks)
        elif choice == "4":
            online_quiz(player, decks)
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Please enter 1, 2, 3, 4 or 5.")


if __name__ == "__main__":
    main()
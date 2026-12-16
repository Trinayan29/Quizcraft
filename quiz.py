import random
from pathlib import Path

QUESTIONS_FILE = Path(__file__).with_name("questions.txt")


def load_questions(path):
    """Read question|answer lines and return a list of dictionaries."""
    questions = []
    with open(path, encoding="utf-8-sig") as file:
        for number, line in enumerate(file, start=1):
            line = line.strip()
            if not line:
                continue

            parts = [part.strip() for part in line.split("|")]
            if len(parts) != 2 or not all(parts):
                print(f"Warning: skipped badly formatted line {number}")
                continue

            questions.append({"question": parts[0], "answer": parts[1]})
    return questions


def ask_question(q):
    """Ask one question. Return True if the answer is correct."""
    print(f"\n{q['question']}")
    reply = input("Your answer: ")
    return reply.strip().lower() == q["answer"].strip().lower()


def ask_how_many(total):
    """Keep asking until the user enters a number from 1 to total."""
    while True:
        choice = input(f"\nHow many questions? (1-{total}): ").strip()
        try:
            count = int(choice)
        except ValueError:
            count = 0
        if 1 <= count <= total:
            return count
        print(f"Please enter a number from 1 to {total}.")


def play_round(questions):
    """Play one quiz round and show the results."""
    shuffled = questions.copy()
    random.shuffle(shuffled)
    selected = shuffled[:ask_how_many(len(shuffled))]

    wrong = []
    for q in selected:
        if ask_question(q):
            print("Correct!")
        else:
            print("Wrong.")
            wrong.append(q)

    score = len(selected) - len(wrong)
    percentage = score / len(selected) * 100
    print(f"\nScore: {score}/{len(selected)} ({percentage:.1f}%)")

    if wrong:
        print("\nReview your wrong answers:")
        for q in wrong:
            print(f"- {q['question']}")
            print(f"  Correct answer: {q['answer']}")


def play_again():
    """Return True for y and False for n."""
    while True:
        choice = input("\nPlay again? (y/n): ").strip().lower()
        if choice in ("y", "n"):
            return choice == "y"
        print("Please enter y or n.")


def main():
    try:
        questions = load_questions(QUESTIONS_FILE)
    except FileNotFoundError:
        print(f"Could not find {QUESTIONS_FILE}")
        return

    if not questions:
        print("No valid questions found.")
        return

    print("=== QuizCraft ===")
    while True:
        play_round(questions)
        if not play_again():
            break
    print("Thanks for playing!")


if __name__ == "__main__":
    main()

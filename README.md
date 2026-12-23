# QuizCraft: Flashcard & Quiz Trainer

A Python terminal quiz app, built for the SkillMe Python Engineering Internship.

## Week 3: Import Questions from a Free API

- "Online quiz" plays 5-10 multiple-choice questions from the [Open Trivia Database](https://opentdb.com)
- Choose easy, medium, hard or any difficulty
- Choices are shuffled and HTML codes are decoded
- Timeouts, no internet and bad responses show a clear message, then offer your local decks
- An online round can be saved as a new deck in `decks.json` and played offline

## Features from Week 2

- Questions are grouped into decks in `decks.json` (Python Basics, DSA Basics)
- Typed and multiple-choice questions (answer with a letter such as `b`)
- Saves results from local decks to `progress.json`, separately for each player
- Stats show attempts and best score per deck
- "Practise my mistakes" only asks the questions you missed last time

## Requirements

Python 3 (tested with Python 3.14.2) and `requests`.

    python -m pip install -r requirements.txt

## How to run

    python main.py

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Menu and user interaction |
| `api.py` | Fetching online questions and handling errors |
| `models.py` | `Question`, `Deck` and `QuizSession` classes |
| `storage.py` | Loading and saving decks and progress |
| `decks.json` | The decks and their questions |
| `progress.json` | Saved results (created automatically on the first run) |
| `test_week2.py`, `test_stretch.py`, `test_week3.py` | Automated tests for Weeks 2 and 3 |
| `quiz.py`, `questions.txt`, `test_quiz.py` | Week 1 terminal quiz and its tests |

## Deck format

Each question has `text`, `answer` and an optional `choices` list:

    {"text": "Type of True?", "answer": "bool", "choices": ["int", "str", "bool", "float"]}

## Run the tests

    python -m unittest -v test_week2 test_stretch test_quiz test_week3

## Week 1: Terminal Quiz from a Text File

The original quiz is still included. Run it with `python quiz.py`.
It reads `question|answer` lines from `questions.txt`.
# QuizCraft: Flashcard & Quiz Trainer

A Python terminal quiz app, built for the SkillMe Python Engineering Internship.

## Week 2: Decks, Classes and Saved Progress

- Questions are grouped into decks in `decks.json` (Python Basics, DSA Basics)
- Typed questions and multiple-choice questions (answer with a letter such as `b`)
- Asks for your name and saves every result to `progress.json`
- Main menu: play a deck, practise my mistakes, view my stats, quit
- Stats show attempts and best score per deck, and each player keeps separate stats
- Stretch goal: "Practise my mistakes" only asks the questions you missed last time

## Requirements

Python 3 (tested with Python 3.14.2). No extra packages needed.

## How to run

    python main.py

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Menu and user interaction |
| `models.py` | `Question`, `Deck` and `QuizSession` classes |
| `storage.py` | Loading decks, saving and reading progress |
| `decks.json` | The decks and their questions |
| `progress.json` | Saved results (created automatically on the first run) |
| `test_week2.py`, `test_stretch.py` | Automated tests for Week 2 |
| `quiz.py`, `questions.txt`, `test_quiz.py` | Week 1 terminal quiz and its tests |

## Deck format

Each question has `text`, `answer` and an optional `choices` list:

    {"text": "Type of True?", "answer": "bool", "choices": ["int", "str", "bool", "float"]}

## Run the tests

    python -m unittest -v test_week2 test_stretch test_quiz

## Week 1: Terminal Quiz from a Text File

The original quiz is still included. Run it with `python quiz.py`.
It reads `question|answer` lines from `questions.txt`.

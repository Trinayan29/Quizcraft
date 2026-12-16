# QuizCraft: Terminal Quiz from a Text File

A Python terminal quiz that reads its questions from a text file.
Built for Week 1 of the SkillMe Python Engineering Internship.

## Features

- Loads questions from `questions.txt`
- Shuffles the questions each round
- Lets you choose how many questions to answer
- Ignores capital letters and extra spaces in answers
- Shows score, percentage and a review of wrong answers
- Skips blank lines, and warns about badly formatted ones
- Lets you play again

## Requirements

Python 3 (tested with Python 3.14.2). No extra packages needed.

## How to run

    python quiz.py

## Question format

One question per line:

    question|answer

## Run the tests

    python -m unittest -v test_quiz

## Project structure

| File | Purpose |
|---|---|
| `quiz.py` | The quiz game |
| `questions.txt` | Questions and answers |
| `test_quiz.py` | Automated tests |

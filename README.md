# StudyMind AI

A study app that turns your own notes into a quiz, grades it, explains every mistake step by step, and then builds a new quiz aimed at the topics you got wrong. Built with Python, Streamlit and the Claude API.

## Screenshots

**1. Add sources:** a PDF of lecture notes plus a Wikipedia page

![Upload screen with a PDF and a web page loaded as study sources](screenshot-upload.png)

**2. Take the quiz:** questions written from those sources

![Quiz screen with two multiple-choice physics questions](screenshot-quiz.png)

**3. Review mistakes:** where you went wrong, a step-by-step solution, tips and a resource for each missed question

![Detailed answer breakdown for two missed questions](screenshot-feedback.png)

## What it does

1. **Upload your material.** Add `.txt`, `.md`, `.pdf` or `.csv` files, or paste a web page URL. Multiple sources are combined into one study set.
2. **Take a quiz.** Choose how many questions (1–50) and a difficulty (Easy, Medium, Hard or Mixed). Claude writes multiple-choice questions based only on your material.
3. **Get feedback.** You get a score, a review of every answer, and, for each question you missed, a breakdown of where you went wrong, a step-by-step path to the right answer, tips, and a suggested resource.
4. **Retake on weak areas.** One click generates a new quiz that targets the concepts you missed from different angles, instead of repeating the same questions.

## How it works

The app makes three kinds of calls to Claude (`claude-sonnet-4-5`):

| Step | What the prompt asks for |
| --- | --- |
| Quiz generation | A set number of questions at a chosen difficulty, returned as a JSON array with a fixed schema (question, options, answer, explanation) |
| Feedback | For each wrong answer: where the student went wrong, solution steps, tips and a resource, returned as JSON. The prompt includes a worked example of the expected output |
| Weak-area retake | New questions that test the missed concepts from different angles and connect related ideas |

Asking for structured JSON lets the app render each part of the response in its own UI element instead of showing one block of text. The app strips stray markdown code fences before parsing, caps fetched web pages at 15,000 characters, and sends at most 20,000 characters of study material per request to keep costs and response times down.

## Run it locally

You need Python 3.9+ and an Anthropic API key from [console.anthropic.com](https://console.anthropic.com).

```bash
pip install -r requirements.txt
```

Set your API key in the same terminal you'll run the app from:

```bash
# Windows (Command Prompt)
set ANTHROPIC_API_KEY=your-key-here

# Windows (PowerShell)
$env:ANTHROPIC_API_KEY="your-key-here"

# macOS / Linux
export ANTHROPIC_API_KEY=your-key-here
```

Then start the app:

```bash
streamlit run app.py
```

It opens in your browser at `http://localhost:8501`. Each quiz costs a fraction of a cent in API usage.

## Tech

Python · Streamlit · Anthropic Python SDK · pdfplumber

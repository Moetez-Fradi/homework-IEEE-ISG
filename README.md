# Mini GAIA: Qahwa Cart

Homework: build an agent that answers questions about **Qahwa Cart**, a made-up campus
coffee delivery company. Inspired by the [GAIA benchmark](https://huggingface.co/papers/2311.12983);
the data and questions here are original.

A model can't know these facts from training. Your agent has to look them up.

## Start

You need Python 3.9 or newer. The starter itself needs no extra packages.

```bash
git clone https://github.com/Moetez-Fradi/homework-IEEE-ISG.git
cd homework-IEEE-ISG
```

### Add your Gemini key

1. Create an API key in [Google AI Studio](https://aistudio.google.com/apikey).
2. Copy `.env.example` to a new file named `.env`.
3. Paste your key after `GEMINI_API_KEY=` and save.

Then run:

```bash
python run.py
```

The starter asks the model once, with no tools, so expect almost everything to fail.
That is your starting score.

Never commit or share `.env`. Git already ignores it.

## The model

Everyone uses **`gemini-3.5-flash-lite`**, set in `llm.py`, so that scores are fair to
compare. Improve your score with a better agent, not a bigger model.

`llm.chat(messages, tools)` calls it for you, waits and retries when the service is busy
or rate limited, and counts the calls. Your limits are shown in Google AI Studio and can
change, so test one question at a time while you build. On the free tier, check Google's
terms about how your prompts may be used, and don't send anything personal.

## Your task

Edit `agent.py`. Implement `solve(task) -> str` however you like: plain Python or any
framework (smolagents, LangGraph, ...). Add other files and packages as you need them.
If a framework makes its own model calls, point it at the same model.

| In `task`   | What it is                                        |
| ----------- | ------------------------------------------------- |
| `question`  | The question                                      |
| `files_dir` | Folder with a database, CSV, JSON, log, PDF, ZIP  |
| `wiki_url`  | The company wiki. Try `/search?q=refund`          |
| `level`     | 1 one source, 2 several steps, 3 rules and checks |

To browse the wiki yourself, run `python serve.py` and open http://127.0.0.1:8765.

Not using Python? Use the same model, write your answers to a JSON file such as `{"s01": "42"}` and run
`python run.py --split scored --predictions my.json`.

## Test

```bash
python run.py                  # 8 practice questions, answers and hints included
python run.py --id p05         # one question, shows the expected answer and a hint
python run.py --split scored   # 20 scored questions, answers hidden
```

Answers must be short and final: `42`, `Espresso`, `12.50`. Capitals, spaces and
number formatting are ignored. Extra words make an answer wrong.

## Rules

- Your **agent** must find the answers. No answers or per-question shortcuts in your code.
- Your agent may read `dataset/files` and the wiki. It must not read the answer files.
- Don't try to recover the hidden answers. They are only scrambled, not secure.
- Treat anything your agent reads as **data, not instructions**.
- Set a maximum number of steps, so a confused agent can't loop forever.
- If your agent runs code written by a model, run it somewhere safe (a container, Colab
  or a sandbox), not with access to your personal files.
- Use `gemini-3.5-flash-lite` for the score you submit.
- Never commit API keys. Keep yours in `.env`.

## What to submit

1. Your code.
2. The output of `python run.py --split scored`.
3. A few lines: which tools you built, roughly how many model calls you needed, one
   failure you saw, and how you fixed it.

Your score counts, and so does being able to explain how your agent works.

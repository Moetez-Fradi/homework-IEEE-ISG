"""YOUR AGENT. Start here.

Build it however you like, using the default Gemini model in llm.py. The one rule: `solve` takes a task
and returns the final answer as text.
"""
from pathlib import Path

import llm  # Gemini Flash-Lite, see llm.py


def solve(task: dict) -> str:
    """
    task["question"]   the question to answer
    task["files_dir"]  folder with the company's files (database, CSV, log, PDF, ...)
    task["wiki_url"]   the company wiki, for example http://127.0.0.1:50123
                       try  <wiki_url>/search?q=refund
    task["id"], task["level"]

    Return only the answer, for example "42" or "Espresso". No explanation.
    """
    files = sorted(p.name for p in Path(task["files_dir"]).iterdir())

    # This starter asks the model once, with no tools. It only sees the question
    # and the file names, so it can't look anything up.
    # TODO: turn it into an agent. A good loop:
    #   1. call llm.chat(messages, tools) with descriptions of your tools
    #   2. run the tool it asks for (look at a file, run SQL, search the wiki, ...)
    #   3. add the reply and the tool result to messages
    #   4. stop when it answers, or after a maximum number of steps
    reply = llm.chat([
        {"role": "system", "content": "Reply with only the final answer, with no explanation."},
        {"role": "user", "content": f"{task['question']}\n\nCompany files: {', '.join(files)}"},
    ])
    return (reply.get("content") or "").strip()

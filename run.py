"""Runs your agent on the questions and scores it.

    python run.py                          practice questions
    python run.py --split scored           the scored questions
    python run.py --id p05                 one question
    python run.py --predictions my.json    score answers made by any other tool
"""
import argparse
import json
import sys
import time
import traceback
from pathlib import Path

import llm
import scorer
import serve

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "dataset"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def is_correct(qid, answer, practice, hashed):
    given = scorer.normalize(answer)
    if qid in practice:
        return given == scorer.normalize(practice[qid]["answer"])
    entry = hashed["answers"][qid]
    return scorer.digest(given, entry["salt"], hashed["iterations"]) == entry["hash"]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--split", choices=["practice", "scored", "all"], default="practice")
    parser.add_argument("--id", help="run a single question")
    parser.add_argument("--predictions", help='JSON file such as {"p01": "42", "p02": "Espresso"}')
    args = parser.parse_args()

    questions = load("questions.json")
    if args.id:
        questions = [q for q in questions if q["id"] == args.id]
    elif args.split != "all":
        questions = [q for q in questions if q["split"] == args.split]
    if not questions:
        sys.exit("No question matches.")

    practice = load("practice_answers.json")
    hashed = load("scored_answers.hashed.json")
    predictions = None
    if args.predictions:
        predictions = json.loads(Path(args.predictions).read_text(encoding="utf-8-sig"))
        wiki_url = None
    else:
        import agent  # imported late so --predictions works even if agent.py is broken
        try:
            llm.api_key()
        except llm.SetupError as problem:
            sys.exit(str(problem))
        wiki_url = serve.start()
        print(f"Model: {llm.MODEL}\n")

    results = []
    for q in questions:
        started, error, calls_before = time.time(), None, llm.calls
        if predictions is not None:
            answer = str(predictions.get(q["id"], ""))
        else:
            task = {"id": q["id"], "level": q["level"], "question": q["question"],
                    "files_dir": str(DATA / "files"), "wiki_url": wiki_url}
            try:
                answer = str(agent.solve(task))
            except llm.SetupError as problem:
                sys.exit(str(problem))
            except Exception:
                answer, error = "", traceback.format_exc()
        seconds = round(time.time() - started, 1)
        ok = is_correct(q["id"], answer, practice, hashed)
        results.append({**q, "answer": answer, "correct": ok, "seconds": seconds, "error": error,
                        "model": llm.MODEL if predictions is None else None, "model_calls": llm.calls - calls_before})

        shown = answer if len(answer) <= 60 else answer[:57] + "..."
        mark = "PASS " if ok else "ERROR" if error else "FAIL "
        print(f"{mark} {q['id']}  level {q['level']}  {seconds:>6}s  {shown}", flush=True)
        if error:
            print("      " + error.strip().splitlines()[-1])
        if not ok and q["id"] in practice and args.id:
            print("      expected:", practice[q["id"]]["answer"])
            print("      hint:    ", practice[q["id"]]["hint"])

    print()
    for level in sorted({r["level"] for r in results}):
        group = [r for r in results if r["level"] == level]
        print(f"Level {level}: {sum(r['correct'] for r in group)}/{len(group)}")
    total = sum(r["correct"] for r in results)
    print(f"Total:   {total}/{len(results)}  ({round(100 * total / len(results))}%)")

    if predictions is None:
        print(f"Model:   {llm.MODEL}, {llm.calls} calls through llm.py")

    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    (out / "last_run.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Details saved to results/last_run.json")


if __name__ == "__main__":
    main()

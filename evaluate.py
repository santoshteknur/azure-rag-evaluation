"""Evaluate normalized policy answers and retrieve evidence locally or from Azure AI Search."""
import argparse
import json
import os
from pathlib import Path
import re

ROOT = Path(__file__).parent
STOP = set("a an and for how is long of the to what when within".split())


def tokens(text):
    return set(re.findall(r"[a-z0-9]+", text.lower())) - STOP


def local_documents(question):
    for name in ("equipment.txt", "travel.txt"):
        yield {"source": name, "content": (ROOT / name).read_text().strip()}


def azure_documents(question):
    from azure.identity import DefaultAzureCredential
    from azure.search.documents import SearchClient

    with DefaultAzureCredential() as credential:
        with SearchClient(os.environ["AZURE_SEARCH_ENDPOINT"],
                          os.environ["AZURE_SEARCH_INDEX"], credential) as client:
            yield from client.search(search_text=question, select=["source", "content"], top=5)


def retrieve(question, documents=local_documents):
    terms = tokens(question)
    scores = [(len(terms & tokens(doc["content"])), doc) for doc in documents(question)]
    scores.sort(key=lambda pair: pair[0], reverse=True)
    # Require a unique best match. Never break ties using document order.
    if not scores or not scores[0][0] or (len(scores) > 1 and scores[0][0] == scores[1][0]):
        return None
    return scores[0][1]


def extract(question, documents=local_documents):
    doc = retrieve(question, documents)
    if doc:
        patterns = {"equipment": r"\b\d+ days\b", "receipt": r"\babove \d+ USD\b"}
        for topic, pattern in patterns.items():
            if topic in tokens(question) and (match := re.search(pattern, doc["content"])):
                return {"answer": match.group(), "sources": [doc["source"]]}
    return {"answer": None, "sources": []}


def grade(trace):
    if trace["reference"] is None:
        return trace["citation"] is None and trace["answer"] is None and trace["sources"] == []
    return (bool(trace["citation"]) and trace["answer"] == trace["reference"]
            and trace["sources"] == [trace["citation"]])


def evaluate(rows):
    if not rows or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Provide unique, nonempty cases")
    mismatches = [r["id"] for r in rows if grade(r["trace"]) is not r["expected"]]
    return {"cases": len(rows), "mismatches": mismatches}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ask")
    parser.add_argument("--azure", action="store_true")
    parser.add_argument("--cases", type=Path, default=ROOT / "cases.json")
    args = parser.parse_args()
    if args.ask:
        print(json.dumps(extract(args.ask, azure_documents if args.azure else local_documents)))
    else:
        if args.azure:
            parser.error("--azure requires --ask")
        report = evaluate(json.loads(args.cases.read_text()))
        print(json.dumps(report))
        raise SystemExit(int(bool(report["mismatches"])))

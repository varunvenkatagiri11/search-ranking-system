# backend/llm_label.py
#
# Uses the Groq API to auto-generate relevance labels (0-3) for the top 10
# search results of a fixed set of DSA queries, then submits them to
# POST /labels so they can be used to train the reranker.
#
# Usage: python llm_label.py   (run from the backend/ directory, with the
# API up at http://localhost:8000 and GROQ_API_KEY set via backend/.env)

import os
import re
import time

import requests
from dotenv import load_dotenv
from groq import Groq, RateLimitError

load_dotenv()

BACKEND_URL = "http://localhost:8000"
MODEL = "groq/compound-mini"
REQUEST_DELAY_SECONDS = 2.0

RATE_LIMIT_MAX_RETRIES = 3
RATE_LIMIT_DEFAULT_WAIT_SECONDS = 10.0
RATE_LIMIT_WAIT_PATTERN = re.compile(r"try again in ([\d.]+)(ms|s)")

QUERIES = [
    "how does a heap work",
    "binary search tree deletion",
    "dynamic programming memoization",
    "linked list vs array",
    "graph BFS traversal",
    "stack queue difference",
    "sorting algorithms comparison",
    "hash table collision resolution",
    "trie data structure autocomplete",
    "recursion vs iteration",
    "AVL tree rotation",
    "dijkstra shortest path",
    "merge sort time complexity",
    "depth first search graph",
    "priority queue implementation",
    "binary search algorithm",
    "red black tree vs AVL",
    "dynamic array vs linked list",
    "breadth first search tree",
    "quicksort worst case",
]

PROMPT_TEMPLATE = """You are a search relevance judge. Rate how relevant this search result is to the query on a scale of 0-3.

Query: {query}
Result Title: {title}
Result Content: {content}
Result Tags: {tags}

Rating scale:
0 = completely irrelevant
1 = somewhat related but not useful
2 = relevant and useful
3 = highly relevant, directly answers the query

Respond with ONLY a single integer 0, 1, 2, or 3. No explanation."""

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def search(query: str) -> list[dict]:
    res = requests.get(
        f"{BACKEND_URL}/search",
        params={"q": query, "size": 10},
    )
    res.raise_for_status()
    return res.json()


def parse_retry_wait_seconds(exc: RateLimitError) -> float:
    match = RATE_LIMIT_WAIT_PATTERN.search(str(exc))
    if not match:
        return RATE_LIMIT_DEFAULT_WAIT_SECONDS
    value, unit = match.groups()
    seconds = float(value) / 1000 if unit == "ms" else float(value)
    return seconds


def judge_relevance(query: str, result: dict) -> int:
    prompt = PROMPT_TEMPLATE.format(
        query=query,
        title=result.get("title", ""),
        content=result.get("content", ""),
        tags=result.get("tags", ""),
    )

    for attempt in range(1, RATE_LIMIT_MAX_RETRIES + 1):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
            )
            break
        except RateLimitError as exc:
            if attempt == RATE_LIMIT_MAX_RETRIES:
                raise
            wait_seconds = parse_retry_wait_seconds(exc)
            print(
                f"Rate limited (attempt {attempt}/{RATE_LIMIT_MAX_RETRIES}), "
                f"waiting {wait_seconds:.1f}s before retrying..."
            )
            time.sleep(wait_seconds)

    raw = response.choices[0].message.content.strip()
    label = int(raw[0])
    return max(0, min(3, label))


def submit_label(query: str, document_id: int, label: int) -> None:
    res = requests.post(
        f"{BACKEND_URL}/labels",
        json={"query": query, "document_id": document_id, "label": label},
    )
    res.raise_for_status()


def main():
    total_labeled = 0

    for query in QUERIES:
        try:
            results = search(query)
        except Exception as exc:
            print(f"Failed to search '{query}': {exc}")
            continue

        for result in results:
            try:
                score = judge_relevance(query, result)
                submit_label(query, result["document_id"], score)
                print(f"Labeled: {query} -> {result['title']} -> {score}")
                total_labeled += 1
            except Exception as exc:
                print(f"Failed to label '{result.get('title')}' for '{query}': {exc}")

            time.sleep(REQUEST_DELAY_SECONDS)

    print(f"\nTotal labels created: {total_labeled}")


if __name__ == "__main__":
    main()

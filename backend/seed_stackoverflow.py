# backend/seed_stackoverflow.py
#
# Seeds the search ranking system with real Stack Overflow questions about
# data structures and algorithms, pulled from the public Stack Exchange API.
#
# Usage: python seed_stackoverflow.py   (run from the backend/ directory,
# with the backend API running at http://localhost:8000)

import time

import requests
from bs4 import BeautifulSoup

STACKEXCHANGE_API = "https://api.stackexchange.com/2.3"
BACKEND_URL = "http://localhost:8000"

TAG_COMBOS = [
    "data-structures",
    "data-structures;array",
    "data-structures;linked-list",
    "data-structures;binary-tree",
    "data-structures;graph",
    "data-structures;hash-table",
    "data-structures;stack",
    "data-structures;queue",
    "data-structures;heap",
    "data-structures;trie",
    "data-structures;binary-search-tree",
    "algorithm;dynamic-programming",
    "algorithm;sorting",
    "algorithm;binary-search",
    "algorithm;recursion",
    "algorithm;backtracking",
]

CONTENT_MAX_LENGTH = 2000
API_DELAY_SECONDS = 0.1


def fetch_questions(tags: str) -> list[dict]:
    response = requests.get(
        f"{STACKEXCHANGE_API}/questions",
        params={
            "order": "desc",
            "sort": "votes",
            "tagged": tags,
            "site": "stackoverflow",
            "filter": "withbody",
            "pagesize": 100,
        },
    )
    response.raise_for_status()
    return response.json().get("items", [])


def html_to_text(html: str) -> str:
    text = BeautifulSoup(html, "html.parser").get_text()
    return text[:CONTENT_MAX_LENGTH]


def index_question(question: dict) -> None:
    document = {
        "title": question["title"],
        "content": html_to_text(question["body"]),
        "url": question["link"],
        "source_type": "stackoverflow",
        "tags": ",".join(question.get("tags", [])),
    }
    res = requests.post(f"{BACKEND_URL}/documents", json=document)
    res.raise_for_status()
    print(f"Indexed: {document['title']}")


def main():
    seen_urls = set()
    indexed_count = 0

    for tags in TAG_COMBOS:
        try:
            print(f"Fetching questions tagged: {tags}")
            questions = fetch_questions(tags)
        except Exception as exc:
            print(f"Failed to fetch questions for tags '{tags}': {exc}")
            continue
        finally:
            time.sleep(API_DELAY_SECONDS)

        for question in questions:
            if "body" not in question:
                continue

            url = question.get("link")
            if not url or url in seen_urls:
                continue
            seen_urls.add(url)

            try:
                index_question(question)
                indexed_count += 1
            except Exception as exc:
                print(f"Failed to index '{question.get('title')}': {exc}")

    print(f"\nDone. Total questions indexed: {indexed_count}")


if __name__ == "__main__":
    main()

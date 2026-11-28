"""Task 2: fetch posts from a public REST API with error handling and fallback."""

import argparse
import json
import logging

import requests

API_URL = "https://jsonplaceholder.typicode.com/posts"
TIMEOUT_SECONDS = 10
NUM_POSTS = 5

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)

FALLBACK_DOCS = [
    {
        "doc_id": -1,
        "title": "Mock document one",
        "content": "This is fallback content used when the API is unavailable.",
        "word_count": 10,
    },
    {
        "doc_id": -2,
        "title": "Mock document two",
        "content": "Another fallback document so downstream code keeps working.",
        "word_count": 9,
    },
]


def transform_post(post):
    """Convert a raw API post into the clean document format."""
    return {
        "doc_id": post["id"],
        "title": post["title"].strip(),
        "content": post["body"].replace("\n", " ").strip(),
        "word_count": len(post["body"].split()),
    }


def fetch_documents(url=API_URL, limit=NUM_POSTS, timeout=TIMEOUT_SECONDS):
    """Fetch the first `limit` posts. Returns fallback docs if anything fails."""
    logger.info("Starting request to %s (timeout=%ss)", url, timeout)
    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()           # raises HTTPError for 4xx/5xx
        posts = response.json()
        documents = [transform_post(p) for p in posts[:limit]]
        logger.info("Request succeeded: fetched %d documents", len(documents))
        return documents

    except requests.exceptions.Timeout:
        logger.warning("Request timed out after %ss. Using fallback documents.", timeout)
    except requests.exceptions.ConnectionError as exc:
        logger.warning("Connection error: %s. Using fallback documents.", exc)
    except requests.exceptions.HTTPError as exc:
        logger.warning("Bad HTTP status: %s. Using fallback documents.", exc)
    except requests.exceptions.RequestException as exc:
        logger.warning("Request failed: %s. Using fallback documents.", exc)
    except (ValueError, KeyError, TypeError) as exc:
        # invalid JSON, or the response is not shaped like we expect
        logger.warning("Unexpected response format: %r. Using fallback documents.", exc)

    return list(FALLBACK_DOCS)


def main():
    parser = argparse.ArgumentParser(description="Fetch sample documents from a REST API.")
    parser.add_argument("--url", default=API_URL, help="Override URL (to test the fallback)")
    args = parser.parse_args()

    documents = fetch_documents(url=args.url)
    print(json.dumps(documents, indent=2))


if __name__ == "__main__":
    main()
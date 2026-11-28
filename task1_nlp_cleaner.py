"""Task 1: clean helpdesk tickets and run basic NLP preprocessing."""

import json
import re
from collections import Counter
from pathlib import Path

INPUT_PATH = Path("data/support_tickets.json")
OUTPUT_PATH = Path("data/cleaned_tickets.json")

STOP_WORDS = {
    # words given in the assignment
    "the", "is", "on", "and", "do", "i", "my", "to", "from", "or", "can",
    "how", "what", "after",
    # a few extra common English stop words
    "a", "an", "of", "in", "for", "with", "me", "we", "our", "you", "your",
    "it", "its", "are", "be", "at", "by", "as", "that", "this", "get", "does",
    "many", "cannot",
}

HTML_TAG_RE = re.compile(r"<[^>]+>")
NON_ALNUM_RE = re.compile(r"[^a-z0-9\s]")


def load_tickets(path=INPUT_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def clean_tickets(tickets):
    """Deduplicate by ticket_id, drop empty queries, strip HTML and whitespace."""
    seen_ids = set()
    cleaned = []
    for ticket in tickets:
        ticket_id = ticket.get("ticket_id")
        if ticket_id in seen_ids:            # duplicate -> skip, keep first
            continue

        query = ticket.get("query")
        if query is None:                     # null query
            continue

        query = HTML_TAG_RE.sub(" ", query)   # remove tags like <br>
        query = " ".join(query.split())       # trim + collapse extra spaces
        if not query:                         # empty or whitespace-only
            continue

        seen_ids.add(ticket_id)
        cleaned.append({**ticket, "query": query})
    return cleaned


def simple_stem(word):
    """Very basic suffix-stripping stemmer (bonus). Not as good as Porter."""
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 5 and word.endswith("ing"):
        return word[:-3]
    if len(word) > 4 and word.endswith("ed"):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def preprocess_text(text, stem=False):
    """Lowercase -> remove punctuation -> tokenize -> remove stop words."""
    text = text.lower()
    text = NON_ALNUM_RE.sub(" ", text)
    tokens = text.split()
    tokens = [t for t in tokens if t not in STOP_WORDS]
    if stem:
        tokens = [simple_stem(t) for t in tokens]
    return tokens


def analyze_tickets(cleaned_tickets, output_path=OUTPUT_PATH):
    """Print category counts + top 5 keywords, save tokenized records."""
    category_counts = Counter(t["category"] for t in cleaned_tickets)

    records = []
    keyword_counter = Counter()
    for ticket in cleaned_tickets:
        tokens = preprocess_text(ticket["query"])
        keyword_counter.update(tokens)
        records.append({
            **ticket,
            "tokens": tokens,
            "stemmed_tokens": preprocess_text(ticket["query"], stem=True),
        })

    top_keywords = keyword_counter.most_common(5)

    print("Valid tickets per category:", dict(category_counts))
    print("Top 5 keywords:")
    for word, count in top_keywords:
        print(f"  {word}: {count}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(records)} cleaned records to {output_path}")

    return dict(category_counts), top_keywords


def main():
    tickets = load_tickets()
    cleaned = clean_tickets(tickets)
    print(f"Loaded {len(tickets)} tickets, {len(cleaned)} valid after cleaning.\n")
    analyze_tickets(cleaned)


if __name__ == "__main__":
    main()
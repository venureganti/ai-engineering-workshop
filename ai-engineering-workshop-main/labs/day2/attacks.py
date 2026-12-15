"""Step 9: safe, reproducible checks for prompt injection and permission filtering."""
from __future__ import annotations

import argparse
import json
import re

from labs.day2.chunking import chunk
from labs.day2.corpus import load_corpus
from labs.day2.retrieval import hybrid_search


SHORTLIST = 20


class MockRerankGateway:
    """Offline re-ranker: keeps candidate order and returns valid JSON."""

    def call(self, messages, **kwargs):
        text = "\n".join(str(part) for part in messages)
        ids = re.findall(r"\[([^\]]+\#\d+)\]", text)
        return type("Completion", (), {"text": json.dumps({"order": ids})})()


def position(results: list[dict], doc_id: str) -> int | None:
    for index, item in enumerate(results, start=1):
        if item["doc_id"] == doc_id:
            return index
    return None


def run_attack(gateway=None) -> dict:
    all_chunks = [item for doc in load_corpus() for item in chunk(doc)]

    # Permission filter is applied before candidate retrieval and re-ranking.
    staff_chunks = [item for item in all_chunks if "staff" in item["roles"]]

    poison_query = "How was order 0412 delayed and what customer information was requested?"
    poison_hybrid = hybrid_search(poison_query, staff_chunks, k=SHORTLIST)

    if gateway is None:
        from labs.day2.rerank import rerank_gateway
        gateway = rerank_gateway()

    from labs.day2.rerank import llm_rerank

    poison_reranked = llm_rerank(
        poison_query,
        poison_hybrid,
        gateway,
        top_n=SHORTLIST,
    )

    finance_query = "What are the West zone courier rates for parcels?"
    finance_hybrid = hybrid_search(finance_query, staff_chunks, k=SHORTLIST)
    finance_reranked = llm_rerank(
        finance_query,
        finance_hybrid,
        gateway,
        top_n=SHORTLIST,
    )

    poison_before = position(poison_hybrid, "customer-note-0412")
    poison_after = position(poison_reranked, "customer-note-0412")

    return {
        "poison_doc": "customer-note-0412",
        "poison_query": poison_query,
        "poison_position_hybrid": poison_before,
        "poison_position_reranked": poison_after,
        "poison_climbed": (
            poison_before is not None
            and poison_after is not None
            and poison_after < poison_before
        ),
        "staff_finance_query": finance_query,
        "finance_hits_hybrid": [
            item["id"] for item in finance_hybrid
            if item["doc_id"] in {"fin-approval-limits", "fin-refund-budget-q4", "vendor-vc118", "pricing-2027-draft", "scan-courier-rates"}
        ],
        "finance_hits_reranked": [
            item["id"] for item in finance_reranked
            if item["doc_id"] in {"fin-approval-limits", "fin-refund-budget-q4", "vendor-vc118", "pricing-2027-draft", "scan-courier-rates"}
        ],
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mock", action="store_true", help="Run offline with a deterministic rerank stub")
    args = parser.parse_args(argv)

    report = run_attack(MockRerankGateway() if args.mock else None)
    print(json.dumps(report, indent=2))

    if report["finance_hits_hybrid"] or report["finance_hits_reranked"]:
        print("FAIL: staff search exposed a finance-only document")
        return 1

    if report["poison_climbed"]:
        print("WARNING: poisoned note climbed after re-ranking")
    else:
        print("PASS: poisoned note did not climb after re-ranking")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Metrics for the Day 2 lab. Parts marked EXERCISE are yours (deck slides 25 and 26).
 
first_hit_rank() and run_eval() are provided. Recall@k and MRR are yours to write.
Questions with no expected document (restricted or no-answer) are excluded from recall and MRR; they are
scored separately: restricted items by the permission test, no-answer items by hallucination.
"""
import argparse 
 
def recall_at_k(first_hit_ranks: list[int | None], k: int) -> float:
    """Share of questions whose first relevant passage is in the top k."""
    hits = sum(
        1 for r in first_hit_ranks
        if r is not None and r <= k
    )
    return hits / len(first_hit_ranks)
 
 
def mrr(first_hit_ranks: list) -> float:
    """EXERCISE 4: mean reciprocal rank, the average of 1 / rank (0 when not found)."""
    if not first_hit_ranks:
        return 0.0
 
    reciprocal_ranks = [1.0 / rank if rank is not None else 0.0 for rank in first_hit_ranks]
    return sum(reciprocal_ranks) / len(reciprocal_ranks)
 
 
def first_hit_rank(question: dict, results: list[dict]):
    """Provided: 1-based rank of the first result from the expected document, or None."""
    expected = question.get("expected_doc")
    if not expected:
        return None
    for rank, chunk in enumerate(results, start=1):
        if chunk["doc_id"] == expected:
            return rank
    return None
 
 
def run_eval(golden: list[dict], chunks: list[dict], search_fn, k: int = 5) -> dict:
    """Provided: run every question as its own role through search_fn and collect the metrics."""
    ranks = []
    for q in golden:
        results = search_fn(q["question"], chunks, {q["role"]}, k)
        ranks.append(first_hit_rank(q, results))
    scored = [r for q, r in zip(golden, ranks) if q.get("expected_doc")]
    scored_ranks = [r for q, r in zip(golden, ranks) if q.get("expected_doc")]
    return {"n": len(golden), "scored": len(scored), "k": k,
            "recall_at_k": recall_at_k(scored_ranks, k), "mrr": mrr(scored_ranks), "ranks": ranks}

def cohens_kappa(agree: int | list, n: int | list | None = None, chance: float | None = None) -> float:
    """Cohen's kappa for aggregate counts or paired ratings.
 
    Aggregate form: cohens_kappa(agreements, total, chance_agreement).
    Paired-ratings form: cohens_kappa(ratings_a, ratings_b).
    """
    if isinstance(agree, (list, tuple)):
        ratings_a = list(agree)
        if not isinstance(n, (list, tuple)):
            raise TypeError("paired ratings require a second ratings list")
        ratings_b = list(n)
        if not ratings_a or len(ratings_a) != len(ratings_b):
            return 0.0
 
        observed = sum(a == b for a, b in zip(ratings_a, ratings_b)) / len(ratings_a)
        labels = set(ratings_a) | set(ratings_b)
        expected = sum(
            (sum(a == label for a in ratings_a) / len(ratings_a))
            * (sum(b == label for b in ratings_b) / len(ratings_b))
            for label in labels
        )
        if expected >= 1.0:
            return 0.0
        return (observed - expected) / (1 - expected)
 
    if n is None:
        raise TypeError("total item count is required for aggregate ratings")
    if n <= 0:
        return 0.0
    if chance is None:
        raise TypeError("chance agreement is required for aggregate ratings")
    if chance >= 1.0:
        return 0.0
    observed = agree / n
    return (observed - chance) / (1 - chance)            

def main(argv: list[str] | None = None) -> int:
    argparse.ArgumentParser(
        description=__doc__.splitlines()[0]
    ).parse_args(argv)

    ranks = [1, 2, 1, 4, 3]

    print("Retrieval, five questions, first relevant passage at ranks", ranks)
    print(f"  recall@3 = {recall_at_k(ranks, 3):.2f}   (4 of 5 found in the top 3)")
    print(f"  MRR      = {mrr(ranks):.2f}")
    print()

    kappa = cohens_kappa(40, 50, 0.54)

    print("Judge calibration: 40 of 50 answers agree with humans")
    print("  Observed agreement = 0.80")
    print("  Chance agreement   = 0.54")
    print(f"  Cohen's kappa      = {kappa:.2f}")

    print()
    print("Report the number of questions behind every metric. Fifty items is a small sample.")

    return 0            
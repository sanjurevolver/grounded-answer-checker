# Grounded Answer Checker

A small, dependency-free Python CLI that checks whether sentence-like claims in an AI answer reuse terms from a policy reference. It returns `SUPPORTED`, `PARTIALLY_SUPPORTED`, `NOT_SUPPORTED`, or `CONTRADICTED` for each claim, along with term coverage and the unmatched words.

## Run it

Python 3.10 or newer; no packages to install.

```bash
python checker.py --reference "Customers may return unopened items within 30 days." --answer "Unopened items may be returned within 30 days. The customer gets a free gift."
```

For longer documents, pass UTF-8 files:

```bash
python checker.py --reference-file policy.txt --answer-file answer.txt --json
```

Run the examples and tests:

```bash
python examples.py
python -m unittest -v
```

## How the check works

The checker splits the answer at sentence endings and line breaks, removes common stop words, then measures the fraction of each claim's remaining terms found anywhere in the reference. At 80% coverage it says `SUPPORTED`; 35-79% is `PARTIALLY_SUPPORTED`; below 35% is `NOT_SUPPORTED`. A close match to a reference sentence with opposite explicit negation is `CONTRADICTED`. These are simple, explicit heuristics, not probabilities.

## Limits and next change

Term overlap can miss paraphrases, combine words from unrelated parts of a long policy, or overlook an important qualifier. The negation check catches only simple explicit flips; it does not prove entailment and should not be used as an automatic customer-facing approval gate. With more time, I would add scope and qualifier checks, then evaluate thresholds on a small labeled set of policy/answer pairs.

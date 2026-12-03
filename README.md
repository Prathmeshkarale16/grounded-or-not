# Grounded or not?

A tiny, dependency-free checker that compares each claim in an answer with a policy reference and labels it `supported`, `partial`, or `unsupported`.

## Run it

Requires Python 3.10 or newer. From this folder:

```sh
python3 grounded_checker.py --reference examples/policy.txt --answer "Customers can return unused items within 30 days."
```

Or pass the answer on standard input:

```sh
printf '%s' "Sale items can be returned." | python3 grounded_checker.py --reference examples/policy.txt
```

The output is JSON with each claim, its verdict, word coverage, and the matched and missing terms. The three worked answers are in `examples/`.

## How the check works

The checker splits the answer into sentence-like claims, removes common function words, and measures what fraction of each claim's remaining words appear anywhere in the reference. Coverage of 80% or higher is `supported`; 40–79% is `partial`; below 40% is `unsupported`. This is deliberately simple and inspectable, not a semantic entailment model.

## Tests

```sh
python3 -m unittest -v
```

## Where it can be wrong

Word overlap can mark a claim as supported even when the reference uses those words to say the opposite (for example, “returns are accepted” versus “returns are not accepted”). It can also miss valid paraphrases with different vocabulary. Treat these labels as triage, not proof.

## With more time

I would add explicit contradiction and negation handling, then evaluate thresholds against a larger set of labeled policy/answer pairs.

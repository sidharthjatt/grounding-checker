# Grounded or not

A small standard-library-only checker that compares each answer sentence with
the reference sentence having the highest content-word coverage. It returns a
verdict, coverage score, and the selected evidence sentence.

## Run

```sh
python checker.py cases/policy.txt cases/supported.txt
python -m unittest
```

The labels are `supported`, `partial`, `unsupported`, and `contradicted`.
Coverage counts lowercased claim words after removing stopwords and divides
the number found in the best reference sentence by the number of claim content
words. The cutoffs are `SUPPORTED_THRESHOLD` and `PARTIAL_THRESHOLD` near the
top of `checker.py`. Number and negation checks use that same best sentence;
when a claim has sufficient overlap and conflicts on either, it is
`contradicted`.

## Known limitation

This is a lexical heuristic, not a language-understanding system. It can miss
paraphrases such as “money back” for “refund,” and may misread a sentence when
the best word-overlap match is not the relevant evidence.

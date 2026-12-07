# grounding-checker

A support assistant answers customers from a policy document, and sometimes it
says things the policy doesn't. This checker takes the policy and the answer and
tells you, sentence by sentence, which parts the policy backs up.

Each sentence of the answer is treated as one claim and gets one of four verdicts:

- supported: the policy says this
- partial: it overlaps with a policy sentence, but not enough to trust it
- unsupported: the policy doesn't say this
- contradicted: it matches a policy sentence but disagrees on a number or a negation

Python 3.9 or later, standard library only.

## Running it

```sh
python checker.py cases/policy.txt cases/partial.txt
python checker.py cases/policy.txt cases/partial.txt --json
python -m unittest -v
```

## How it decides

The policy and the answer are split into sentences. Words are lowercased,
stopwords are dropped, number words become digits ("thirty" becomes 30) and a
plural "s" is stripped.

For each claim I find the policy sentence that contains the largest share of the
claim's words. That share is the coverage score, and that sentence is the evidence.

- Coverage below 0.35 means unsupported.
- If the claim has a number the evidence doesn't, and the evidence has its own
  number, it's contradicted. Same if only one of the two is negated.
- Otherwise 0.80 or more is supported and anything in between is partial.
- A number the policy never mentions keeps a claim from being supported.

I kept contradicted as a separate label because it's the worst mistake a support
bot can make here. "Refunds are available within 30 days" against a 14-day policy
looks like a perfectly good answer to the customer.

## Cases

The policy in `cases/policy.txt` is a made-up refund policy with two numbers and
one "cannot", so both the number and the negation checks get exercised.

- `supported.txt`: two correct claims, reworded. Expected: supported, supported.
- `unsupported.txt`: a warranty and store credit the policy never mentions.
  Expected: unsupported, unsupported.
- `partial.txt`: one correct claim and one invented one. Expected: supported,
  unsupported.
- `contradicted.txt`: a 30-day window and refundable sale items. Expected:
  contradicted, contradicted.
- `off_topic.txt`: weekend support hours. Expected: unsupported.

## Where it gets it wrong

It matches words, not meaning, and these are the failures I found while testing it:

- "Money back" doesn't match "refund", so a correct paraphrase comes back
  unsupported. There's an `expectedFailure` test for this.
- "We cover the return shipping cost on every order." is only partial, although
  the policy says customers pay. There's no negation word, so nothing flags it.
- "Refunds are available within 14 days of delivery without a receipt." is
  contradicted, because "without" counts as a negation. It's really an added
  condition and should be unsupported.
- "Refunds are available within 14 days of delivery, and gift cards cannot be
  refunded." is contradicted even though both halves are true. The whole sentence
  is compared with one policy sentence, and that one isn't negated.
- A claim that combines two policy sentences scores lower than it should, since
  only one sentence counts as evidence.
- Abbreviations like "e.g." break the sentence splitting.
- The thresholds were picked on these few cases, not on real answers.

## What I'd change next

I'd collect a labelled set of real assistant answers and measure precision and
recall for the unsupported and contradicted labels, since a wrong "supported" is
the error that reaches customers. Then I'd send only the partial claims to a
second check (an NLI model or an LLM judge). That way the extra cost and latency
only apply to the uncertain claims, and this checker stays as the fallback.
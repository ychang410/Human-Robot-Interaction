# Linguistic parameter recipe (LLM labeling / generation)

Use this document as a **specification** when prompting an LLM to annotate utterances or to generate guided-navigation instructions with controlled linguistic style.

**See also:** [`assertiveness-scoring-system.md`](assertiveness-scoring-system.md) for the numeric score `S = 100 * A / (A + M)` and feature weights (**I, D, U, Y, H, R, W, E**).

---

## Summary table

| Parameter | Definition | How to measure | Example lexical cues (not exhaustive) |
|-----------|------------|----------------|----------------------------------------|
| **Directive force** | Degree of command/urgency implied by words, not just the verb | Count the presence of any directive/urgency cue | `now`, `immediately`, `proceed`, `halt`, `caution`, `danger`, `alert`, `must`, `need to`, `required`, `follow`, `maintain`, `stop` |
| **Mitigation / softening / downtoner** | Degree of indirectness or softening | Count softening tokens | **Softeners/indirectors:** `please`, `could`, `would`, `might`, `maybe`, `perhaps`, `when you're ready`, `if you prefer` · **Understaters:** `a bit`, `about` · **Hedges:** `do something about`, `sort of`, `in a way`, `suggest` · **Consultative:** `do you think?` |
| **Reassurance / support** | Explicit care/comfort framing | Count reassurance tokens | `it's okay`, `you're safe`, `I've got you`, `we'll do it together`, `nice and easy`, `of course` |
| **Pronoun framing** | “You” vs impersonal vs “we/let’s” framing | Classify dominant frame (assertiveness tier: you-framing high → we/let’s low) | **You-framing (high assertive):** `you turn`, `you should` · **Impersonal (mid):** `Please turn` (no you/we) · **We/Let’s (low assertive):** `let's turn`, `we'll go` |
| **Explanation presence** | Adds a brief reason/purpose clause | Binary: no explanation **= 0** · with explanation **= 1** | e.g. `…to keep you safe`; `…because the sidewalk is closed` |
| **Sentence length** | Average number of words | Controlled by script design; use as a generation constraint | Shorter ↔ more “aggressive” tone; longer ↔ more “submissive”/mitigated tone (design choice) |
| **Suggestion form** | Surface form of the request | Binary: imperative/command **= 1** · suggestion/question **= 0** | **Imperative:** `turn left`, `stop` · **Suggestion/interrogative:** `shall we turn left?`, `would you like to…?` |
| **Evaluative tone / sentiment** | Complimentary vs judgmental wording | Binary: judgmental / negative sentiment **= 1** · complimentary / positive sentiment **= 0** | **Negative:** `This is wrong/bad`, `You are making a mistake` · **Positive:** gratitude, deference—`You're doing such a good job`, `I really appreciate…`, `Nice work`, `Great`, `wow!` |
| **Negative words** | Presence of prohibitive or strongly negative openers | Binary: negative tokens present **= 1** · no such tokens **= 0** | `Don't…`, `Never…`, and similar negation-heavy directives |

---

## Per-parameter detail (for prompts)

### 1. Directive force

- **Definition:** How much the utterance signals command or urgency beyond the main verb.
- **Measure:** Count occurrences of directive/urgency cues (or presence vs absence, depending on study design).

### 2. Mitigation / softening / downtoner

- **Definition:** Indirectness, politeness, hedging, understating.
- **Measure:** Count softening tokens (by category if needed: softeners, understaters, hedges, consultative devices).

### 3. Reassurance / support

- **Definition:** Explicit emotional support or safety framing.
- **Measure:** Count reassurance tokens.

### 4. Pronoun framing

- **Definition:** Who the instruction is socially “addressed” to via pronouns.
- **Tiers (assertiveness):** You-framing (high) → Impersonal (mid) → We/Let’s (low).

### 5. Explanation presence

- **Coding:** `0` = no reason/purpose clause · `1` = includes a brief rationale (safety, obstacle, goal).

### 6. Sentence length

- **Measure:** Word count per sentence (or mean over utterance). **Design:** tie length to intended social tone (short↔assertive, long↔soft).

### 7. Suggestion form

- **Coding:** `1` = imperative/command surface · `0` = suggestion or question surface.

### 8. Evaluative tone / sentiment

- **Coding:** `1` = judgmental / negative evaluative wording · `0` = complimentary / positive evaluative wording.  
  *(If neither appears, define a third label or default in your protocol.)*

### 9. Negative words

- **Coding:** `1` = utterance contains prohibitive/negative framing (e.g. “Don’t…”, “Never…”) · `0` = otherwise.

---

## Copy-paste: compact LLM instruction block

You may paste the following into a system or developer message.

```text
You annotate or generate short natural-language navigation guidance for a guided robot dog.

Apply these parameters to each utterance (or generate to match target values):

1) Directive force — Count directive/urgency cues: now, immediately, proceed, halt, caution, danger, alert, must, need to, required, follow, maintain, stop.

2) Mitigation / softening — Count softeners: please, could, would, might, maybe, perhaps, when you're ready, if you prefer; understaters: a bit, about; hedges: do something about, sort of, in a way, suggest; consultative: do you think?

3) Reassurance / support — Count reassurance: it's okay, you're safe, I've got you, we'll do it together, nice and easy, of course.

4) Pronoun framing — Classify: You-framing (high assertive: you turn, you should) vs Impersonal mid (e.g. Please turn) vs We/Let's (low: let's turn, we'll go).

5) Explanation presence — Binary: 0 = no brief reason; 1 = includes purpose/reason (e.g. to keep you safe; because the sidewalk is closed).

6) Sentence length — Report word count; for generation, shorter tends to read more assertive, longer more soft/submissive unless otherwise specified.

7) Suggestion form — Binary: 1 = imperative/command (turn left, stop); 0 = suggestion/question (shall we turn left? would you like to…?).

8) Evaluative tone — Binary: 1 = judgmental/negative (wrong, bad, mistake); 0 = complimentary/positive (good job, appreciate, nice work, great, wow).

9) Negative words — Binary: 1 = strong prohibition/negative openers (Don't…, Never…); 0 = no such pattern.

Output format: follow the user’s schema (JSON line, table, etc.). Cue lists are examples, not exhaustive; use the definitions for edge cases.
```

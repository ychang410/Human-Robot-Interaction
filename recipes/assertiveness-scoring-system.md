# Assertiveness scoring system

Companion to [`llm-linguistic-parameter-recipe.md`](llm-linguistic-parameter-recipe.md). Use this to **compute a numeric assertiveness score** \(S\) from coded features, or to **prompt an LLM** to generate low/mid/high assertiveness variants of the same navigation content.

---

## Score bands

| Score range | Interpretation |
|-------------|----------------|
| **0–40** | Low assertiveness (submissive / supportive) |
| **40–70** | Mid assertiveness (neutral / procedural) |
| **70–100** | High assertiveness (directive / urgent) |

---

## Core formula

\[
S = 100 \cdot \frac{A}{A + M}
\]

- **\(A\)** aggregates **directive** strength.
- **\(M\)** aggregates **mitigation / softening** (plus a small baseline so \(M\) is never trivially zero when using the formula as written).

### Directive term

\[
A = 4I + 3D + 2U + 2Y
\]

### Mitigation term

\[
M = 4H + 2R + 2W + 1E + 2
\]

The **\(+2\)** is a **baseline constant**: it prevents degenerate behavior when all softening counts are zero (so \(M\) still has a floor and \(S\) does not snap to 100 solely because \(M=0\)).

---

## Parameters (coding)

| Param | Type | Meaning | Examples |
|-------|------|---------|----------|
| **I** | Binary (0/1) | Imperative sentence | “Turn left.” |
| **D** | Count | Directive verbs | turn, follow, continue, stop |
| **U** | Count | Urgency cues | now, immediately, halt |
| **Y** | Binary (0/1) | You-framing | “You turn left.” |
| **H** | Count | Mitigation / hedges | please, maybe, could |
| **R** | Count | Reassurance | “You’re safe”, “it’s okay” |
| **W** | Binary (0/1) | We / collaborative framing | “We’ll turn left.” |
| **E** | Binary (0/1) | Explanation clause | “because the sidewalk is closed” |

---

## Weights

| Parameter | Weight | Used in |
|-----------|--------|---------|
| Imperative **I** | 4 | \(A\) |
| Directive verbs **D** | 3 | \(A\) |
| Urgency cues **U** | 2 | \(A\) |
| You-framing **Y** | 2 | \(A\) |
| Mitigation / hedges **H** | 4 | \(M\) |
| Reassurance **R** | 2 | \(M\) |
| We-framing **W** | 2 | \(M\) |
| Explanation **E** | 1 | \(M\) |
| Baseline constant | +2 | \(M\) |

---

## Pronoun framing rules

| Framing | Coding |
|---------|--------|
| We / Let’s | \(W = 1\) |
| Impersonal | \(W = 0\), \(Y = 0\) |
| You / should / must (you-directed assertive) | \(Y = 1\) |

*(Resolve conflicts by your study protocol; e.g. “Let’s go” usually sets \(W=1\) and not \(Y=1\).)*

---

## Typical linguistic patterns

### Low assertiveness

- We-framing  
- Hedges or softer tone  
- Often **no** bare imperatives (per examples below)

**Example:** “We’ll walk straight for about 50 feet.”

### Mid assertiveness

- Imperative present  
- Often **one** mitigation marker (e.g. “please”)  
- Neutral tone  

**Example:** “Please walk straight for 50 feet.”

### High assertiveness

- Imperative  
- Urgency markers  
- Little or no mitigation  

**Example:** “Walk straight 50 feet now.”

---

## Minimal prompt template (script generation)

Reuse or adapt:

```text
Generate three versions of the same navigation instruction with low (0–40), mid (40–70), and high (70–100) assertiveness using this scoring system:

S = 100 * A / (A + M)
A = 4*I + 3*D + 2*U + 2*Y
M = 4*H + 2*R + 2*W + 1*E + 2

Where I,D,U,Y,H,R,W,E are coded as in the assertiveness spec (imperative, directive verb count, urgency count, you-framing, hedge count, reassurance count, we-framing, explanation).

Only change linguistic assertiveness markers (imperatives, mitigation, urgency, pronoun framing). Keep propositional content and step order identical.
```

---

## Implementation note

For a **programmatic** scorer, see [`assertiveness-scoring-system.yaml`](assertiveness-scoring-system.yaml) (same formulas and weights in parseable form).

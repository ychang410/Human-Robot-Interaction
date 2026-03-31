# GPT API scenario-generation pipeline

Generation is driven by **fusing** two specs:

1. **`recipes/llm-linguistic-parameter-recipe.md`** — cue definitions (directive force, mitigation, reassurance, pronoun framing, explanation, length, suggestion form, sentiment, negation).
2. **`recipes/assertiveness-scoring-system.md`** — numeric **S**, features **I, D, U, Y, H, R, W, E**, and bands **low / mid / high**.

The model uses that fusion for **surface form** (what to say and how strongly). **Propositional content** stays the same across the three variants on each turn.

---

## 1. Data flow

1. **Inputs**
   - `run_id` + `bundle_scenario_id`, **or**
   - `--functions C D E …` (each letter should appear once in the ordered list).

2. **Event expansion (deterministic; no LLM)**
   - **Default:** **round-robin interleaving** across functions (`C1, D1, C2, D2, …`) so C/D (etc.) mix into one narrative thread.
   - **Optional:** `--block-order` — concatenate blocks in letter order (`C1…C6` then `D1…D4`).
   - Taxonomy: `scenarios/interaction-functions-a-g.yaml`.

3. **Model call**
   - One completion for the whole connected scenario when feasible.
   - **Setting default:** walking trip to the **grocery store** (override with `--setting`).
   - Prompts require **cross-turn continuity**: each event bridges from the prior beat (time/space/causal), reuses invented details, and avoids disjoint skits.

4. **Output**
   - Each turn includes **`content_summary`** plus **`variants.low` / `.mid` / `.high`**. Each variant uses **`exchanges`**: ping-pong `{ "role": "guide" | "user", "utterance": "..." }`. **User lines must be identical** across the three bands for that event; **only guide (robot) lines** change with assertiveness. **Across different events**, user wording should vary naturally (avoid repeating a single ack like “Okay.” every time). Same exchange count and role order in all three variants for a given event. **`estimated_S`** in-band; **`notes`** tie to recipe + scoring.
   - See `llm/scenario_output.schema.json`.

**Bands for `estimated_S` validation in code:** low ∈ [0, 40], mid ∈ [40, 70], high ∈ [70, 100].

---

## 2. Prompt roles

| Layer | Role |
|--------|------|
| **System** | Role; fused **recipe + scoring** summary; grocery trip frame; JSON only; **strict event order**; same content across variants; three bands per turn. |
| **User** | Ordered `EVENTS_JSON`, `language`, `setting`, meta placeholders. |

Function **F** turns may use `user_utterance` where appropriate.

---

## 3. GPT API usage

- **Endpoint**: Chat Completions (`/v1/chat/completions`).
- **Model**: env `SCENARIO_MODEL` (default `gpt-4o-mini`).
- **Response shape**: `response_format: { "type": "json_object" }`.

---

## 4. Repository layout

| Path | Purpose |
|------|---------|
| `llm/prompts/system_scenario_writer.txt` | System prompt (recipe + **S** fused) |
| `llm/prompts/user_scenario_template.txt` | User template |
| `llm/scenario_output.schema.json` | Expected JSON shape |
| `llm/generate_scenario.py` | YAML → expand (interleave or block) → API → validate |

---

## 5. Example commands

```bash
# Prefer env var; otherwise `generate_scenario.py` reads `apikey.txt` in the repo root (gitignored).
export OPENAI_API_KEY="sk-..."
python llm/generate_scenario.py --run run_1 --scenario-id run_1_scenario_1 --language en --out out/run1_s1.json

python llm/generate_scenario.py --functions C D --language en --out out/cd.json
python llm/generate_scenario.py --functions C D --block-order --out out/cd_blocks.json

# No API — schema-valid stub (tests interleaving + validation only)
python llm/generate_scenario.py --functions C D --dry-run --out out/cd_stub.json
```

---

## 6. Quality and reproducibility

- Lower `temperature` for stabler wording.  
- Validator checks: `event_code` sequence, `variants.*.estimated_S` in band.  
- For paper **S**, you can recompute from annotations using the scoring system instead of trusting `estimated_S` alone.

---

## 7. Extensions

- Post-hoc rule-based or human coding for **I–E** and formula **S**.  
- Chunked generation if context limits bite; keep a short state summary between chunks.

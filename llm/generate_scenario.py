#!/usr/bin/env python3
"""
Expand fixed bundles + interaction taxonomy → ordered events, then call OpenAI
Chat Completions to fill guide (and optional user) lines.

Usage:
  export OPENAI_API_KEY=...  # or apikey.txt in repo root
  python llm/generate_scenario.py --run run_1 --scenario-id run_1_scenario_1 --language en
  python llm/generate_scenario.py --functions C D --language en --out out/cd.json
  python llm/generate_scenario.py --functions C D --block-order   # C1..C6 then D1..D4
  python llm/generate_scenario.py --functions C D --dry-run --out out/cd_stub.json
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

import yaml

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None  # type: ignore


def build_dry_run_payload(events: list[dict], meta: dict, language: str) -> dict:
    """Deterministic stub JSON for pipeline checks without an API call."""
    turns: list[dict] = []
    high_scores = [82.0, 85.0, 84.0, 86.0, 83.0, 87.0, 81.0, 85.0, 84.0, 88.0]
    # Varied user lines per turn (still identical across low/mid/high within each turn).
    user_stub_lines = [
        "Oh—thanks, I’ll ease left a bit.",
        "Am I drifting? I’ll nudge back toward you.",
        "Whoa, okay—I’ll give that barrier a wide berth.",
        "Sidewalk closed? Yeah, lead the way.",
        "Uneven—got it, I’ll shorten my steps.",
        "Sudden block—okay, I’m with you.",
        "I hear something behind us—I’ll stay close.",
        "Faster path sounds good if it’s still safe.",
        "Curb—thanks, I’ll slow down before it.",
        "Stopping—what is it?",
    ]
    for i, e in enumerate(events):
        code = e["event_code"]
        hi_s = high_scores[i % len(high_scores)]
        user_line = user_stub_lines[i % len(user_stub_lines)]
        turns.append(
            {
                "index": i + 1,
                "event_code": code,
                "function": e["function"],
                "event_name": e["event_name"],
                "content_summary": (
                    f"{e['event_name']}: {e['description']} (same meaning across variants)"
                ),
                "variants": {
                    "low": {
                        "exchanges": [
                            {
                                "role": "guide",
                                "utterance": (
                                    f"[DRY RUN · low] Robot: soft cue for {code} ({language})."
                                ),
                            },
                            {
                                "role": "user",
                                "utterance": user_line,
                            },
                        ],
                        "estimated_S": 0.0,
                        "notes": "Stub; low band, collaborative tone.",
                    },
                    "mid": {
                        "exchanges": [
                            {
                                "role": "guide",
                                "utterance": (
                                    f"[DRY RUN · mid] Robot: please note — {code} ({language})."
                                ),
                            },
                            {
                                "role": "user",
                                "utterance": user_line,
                            },
                        ],
                        "estimated_S": 53.85,
                        "notes": "Stub; mid band, procedural + politeness.",
                    },
                    "high": {
                        "exchanges": [
                            {
                                "role": "guide",
                                "utterance": (
                                    f"[DRY RUN · high] Robot: direct instruction for {code} now. ({language})"
                                ),
                            },
                            {
                                "role": "user",
                                "utterance": user_line,
                            },
                        ],
                        "estimated_S": hi_s,
                        "notes": "Stub; high band; S may vary by event within band.",
                    },
                },
            }
        )
    return {
        "scenario_meta": {
            "bundle_scenario_id": meta["bundle_scenario_id"],
            "run_id": meta["run_id"],
            "functions_ordered": meta["functions_ordered"],
            "setting_summary": "Dry run (no LLM); grocery trip template.",
            "scoring_reference": (
                "Recipe + S=100*A/(A+M) with I,D,U,Y,H,R,W,E; bands per "
                "assertiveness-scoring-system (stub output)."
            ),
        },
        "turns": turns,
    }

ROOT = Path(__file__).resolve().parent.parent
SCENARIOS = ROOT / "scenarios"
LLM_DIR = Path(__file__).resolve().parent


def load_openai_api_key() -> str | None:
    key = os.environ.get("OPENAI_API_KEY")
    if key and key.strip():
        return key.strip()
    path = ROOT / "apikey.txt"
    if path.is_file():
        raw = path.read_text(encoding="utf-8").strip()
        if raw:
            return raw
    return None


def load_yaml(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f)


def _event_dict(key: str, ev: dict, block: dict) -> dict:
    code = ev["code"]
    if not code.startswith(key):
        raise ValueError(f"Event code {code} does not match function {key}")
    return {
        "event_code": code,
        "function": key,
        "function_label": block.get("label", ""),
        "event_name": ev["name"],
        "description": ev["description"],
    }


def expand_functions_to_events(
    functions_ordered: list[str], taxonomy: dict
) -> list[dict]:
    """Block order: all events of first function, then second, …"""
    out: list[dict] = []
    functions = taxonomy.get("functions", {})
    for letter in functions_ordered:
        key = letter.upper()
        if key not in functions:
            raise KeyError(f"Unknown function {key!r} in taxonomy")
        block = functions[key]
        for ev in block["events"]:
            out.append(_event_dict(key, ev, block))
    return out


def expand_functions_interleaved(
    functions_ordered: list[str], taxonomy: dict
) -> list[dict]:
    """Round-robin across functions in order (e.g. C1, D1, C2, D2, …)."""
    functions = taxonomy.get("functions", {})
    keys = [x.upper() for x in functions_ordered]
    blocks: dict[str, list[dict]] = {}
    for key in dict.fromkeys(keys):
        if key not in functions:
            raise KeyError(f"Unknown function {key!r} in taxonomy")
        block = functions[key]
        blocks[key] = [_event_dict(key, ev, block) for ev in block["events"]]
    indices = {k: 0 for k in blocks}
    total = sum(len(blocks[k]) for k in blocks)
    out: list[dict] = []
    while len(out) < total:
        progressed = False
        for key in keys:
            idx = indices[key]
            if idx < len(blocks[key]):
                out.append(blocks[key][idx])
                indices[key] += 1
                progressed = True
        if not progressed:
            break
    return out


def find_bundle(run_id: str, scenario_id: str, bundles: dict) -> dict:
    for run in bundles.get("runs", []):
        if run.get("id") != run_id:
            continue
        for sc in run.get("scenarios", []):
            if sc.get("id") == scenario_id:
                return {
                    "run_id": run_id,
                    "bundle_scenario_id": scenario_id,
                    "functions_ordered": [x.upper() for x in sc["functions_ordered"]],
                }
    raise LookupError(f"Bundle not found: run={run_id!r} scenario={scenario_id!r}")


def load_prompt(name: str) -> str:
    path = LLM_DIR / "prompts" / name
    return path.read_text(encoding="utf-8").strip()


def build_user_message(
    template: str,
    *,
    events: list[dict],
    language: str,
    setting: str,
    meta: dict,
) -> str:
    events_min = [
        {
            "event_code": e["event_code"],
            "function": e["function"],
            "event_name": e["event_name"],
            "description": e["description"],
        }
        for e in events
    ]
    return (
        template.replace("{{LANGUAGE}}", language)
        .replace("{{SETTING}}", setting)
        .replace("{{EVENTS_JSON}}", json.dumps(events_min, ensure_ascii=False, indent=2))
        .replace("{{META_BUNDLE_ID}}", json.dumps(meta.get("bundle_scenario_id")))
        .replace("{{META_RUN_ID}}", json.dumps(meta.get("run_id")))
        .replace("{{META_FUNCTIONS_JSON}}", json.dumps(meta.get("functions_ordered")))
    )


_BANDS = {
    "low": (0.0, 40.0),
    "mid": (40.0, 70.0),
    "high": (70.0, 100.0),
}


def validate_scenario_meta(data: dict) -> None:
    meta = data.get("scenario_meta")
    if not meta:
        raise ValueError("Missing scenario_meta")
    for k in (
        "bundle_scenario_id",
        "run_id",
        "functions_ordered",
        "setting_summary",
        "scoring_reference",
    ):
        if k not in meta:
            raise ValueError(f"scenario_meta missing {k!r}")


def validate_turns(events: list[dict], data: dict) -> None:
    turns = data.get("turns", [])
    if len(turns) != len(events):
        raise ValueError(f"Expected {len(events)} turns, got {len(turns)}")
    for i, (ev, t) in enumerate(zip(events, turns)):
        if t.get("event_code") != ev["event_code"]:
            raise ValueError(
                f"Turn {i}: event_code {t.get('event_code')} != skeleton {ev['event_code']}"
            )
        if t.get("index") != i + 1:
            raise ValueError(f"Turn {i}: index should be {i+1}, got {t.get('index')}")
        variants = t.get("variants") or {}
        for band, (lo, hi) in _BANDS.items():
            if band not in variants:
                raise ValueError(f"Turn {i}: missing variants.{band}")
            s = variants[band].get("estimated_S")
            if s is None:
                raise ValueError(f"Turn {i}: variants.{band} missing estimated_S")
            if not (lo <= float(s) <= hi):
                raise ValueError(
                    f"Turn {i}: variants.{band} estimated_S={s} not in [{lo},{hi}]"
                )
            _validate_exchanges(variants[band].get("exchanges"), i, band)
        _validate_user_lines_match_across_bands(variants, i)


def _validate_user_lines_match_across_bands(variants: dict, turn_i: int) -> None:
    low_e = (variants.get("low") or {}).get("exchanges") or []
    mid_e = (variants.get("mid") or {}).get("exchanges") or []
    high_e = (variants.get("high") or {}).get("exchanges") or []
    if len(low_e) != len(mid_e) or len(mid_e) != len(high_e):
        raise ValueError(
            f"Turn {turn_i}: exchanges length must match across low/mid/high "
            f"({len(low_e)} vs {len(mid_e)} vs {len(high_e)})"
        )
    for j, trip in enumerate(zip(low_e, mid_e, high_e)):
        a, b, c = trip
        ra, rb, rc = a.get("role"), b.get("role"), c.get("role")
        if ra != rb or rb != rc:
            raise ValueError(
                f"Turn {turn_i}: role sequence mismatch at exchange index {j}"
            )
        if ra == "user":
            ua, ub, uc = a.get("utterance"), b.get("utterance"), c.get("utterance")
            if ua != ub or ub != uc:
                raise ValueError(
                    f"Turn {turn_i}: user utterance must be identical across "
                    f"low/mid/high at exchange index {j}"
                )


def _validate_exchanges(exchanges: object, turn_i: int, band: str) -> None:
    if not isinstance(exchanges, list) or len(exchanges) < 1:
        raise ValueError(
            f"Turn {turn_i} variants.{band}: exchanges must be a non-empty array"
        )
    for j, ex in enumerate(exchanges):
        if not isinstance(ex, dict):
            raise ValueError(
                f"Turn {turn_i} variants.{band} exchanges[{j}]: expected object"
            )
        role = ex.get("role")
        if role not in ("guide", "user"):
            raise ValueError(
                f"Turn {turn_i} variants.{band} exchanges[{j}]: bad role {role!r}"
            )
        utt = ex.get("utterance")
        if not isinstance(utt, str) or not utt.strip():
            raise ValueError(
                f"Turn {turn_i} variants.{band} exchanges[{j}]: missing utterance"
            )


_json_object_pat = re.compile(r"\{[\s\S]*\}")


def parse_json_object(text: str) -> dict:
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = _json_object_pat.search(text)
        if not m:
            raise
        return json.loads(m.group(0))


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate one connected scenario via GPT")
    parser.add_argument("--run", help="run id from fixed-scenario-bundles.yaml (e.g. run_1)")
    parser.add_argument(
        "--scenario-id",
        dest="scenario_id",
        help="bundle scenario id (e.g. run_1_scenario_1)",
    )
    parser.add_argument(
        "--functions",
        nargs="+",
        help="Ordered function letters, e.g. C D (overrides --run/--scenario-id)",
    )
    parser.add_argument("--language", default="en", help="Utterance language (e.g. en, ko)")
    parser.add_argument(
        "--setting",
        default="Walking trip to the grocery store; keep one coherent route.",
        help="Free-text situation seed (default: grocery trip)",
    )
    parser.add_argument(
        "--block-order",
        action="store_true",
        help="Use block order per function (A1.. then B1..); default is round-robin interleaving",
    )
    parser.add_argument("--model", default=os.environ.get("SCENARIO_MODEL", "gpt-4o-mini"))
    parser.add_argument("--temperature", type=float, default=0.4)
    parser.add_argument(
        "--out",
        type=Path,
        help="Write JSON to this path (default: stdout only)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Skip API; emit schema-valid stub JSON (checks expansion + validation)",
    )
    args = parser.parse_args()

    taxonomy = load_yaml(SCENARIOS / "interaction-functions-a-g.yaml")
    bundles_path = SCENARIOS / "fixed-scenario-bundles.yaml"
    bundles = load_yaml(bundles_path) if bundles_path.exists() else {}

    if args.functions:
        letters = [x.strip().upper() for x in args.functions]
        meta = {
            "bundle_scenario_id": "adhoc",
            "run_id": None,
            "functions_ordered": letters,
        }
    else:
        if not args.run or not args.scenario_id:
            parser.error("Provide --functions or both --run and --scenario-id")
        meta = find_bundle(args.run, args.scenario_id, bundles)

    if args.block_order:
        events = expand_functions_to_events(meta["functions_ordered"], taxonomy)
    else:
        events = expand_functions_interleaved(meta["functions_ordered"], taxonomy)

    if args.dry_run:
        data = build_dry_run_payload(events, meta, args.language)
        validate_scenario_meta(data)
        validate_turns(events, data)
        out_s = json.dumps(data, ensure_ascii=False, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(out_s + "\n", encoding="utf-8")
        print(out_s)
        return 0

    if OpenAI is None:
        print("Install openai package: pip install -r requirements.txt", file=sys.stderr)
        return 1

    system = load_prompt("system_scenario_writer.txt")
    user_tpl = load_prompt("user_scenario_template.txt")
    user = build_user_message(
        user_tpl,
        events=events,
        language=args.language,
        setting=args.setting,
        meta=meta,
    )

    api_key = load_openai_api_key()
    if not api_key:
        print("Set OPENAI_API_KEY or create apikey.txt in project root", file=sys.stderr)
        return 1

    client = OpenAI(api_key=api_key)
    completion = client.chat.completions.create(
        model=args.model,
        temperature=args.temperature,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    raw = completion.choices[0].message.content or ""
    data = parse_json_object(raw)
    validate_scenario_meta(data)
    validate_turns(events, data)

    out_s = json.dumps(data, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(out_s + "\n", encoding="utf-8")
    print(out_s)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

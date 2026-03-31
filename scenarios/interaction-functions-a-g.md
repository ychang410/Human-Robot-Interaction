# Interaction functions & events (A–G)

Scenario building blocks for **guided robot dog** experiments. Each **event code** (e.g. `B1`) is one atomic interaction type you can place in a script; pair with assertiveness targets from [`../recipes/assertiveness-scoring-system.md`](../recipes/assertiveness-scoring-system.md).

**Frozen 2/2/3 function bundles** (three independent draws, no more random picks): [`fixed-scenario-bundles.yaml`](fixed-scenario-bundles.yaml).

---

## A — Route initiation & planning

| Code | Event name | Description |
|------|------------|-------------|
| **A1** | Journey start | Initiate movement toward destination |
| **A2** | Destination confirmation | Confirm intended destination |
| **A3** | Route overview | Brief preview of path characteristics |
| **A4** | Pace calibration | Ask or adjust walking speed |

---

## B — Routine directional guidance

| Code | Event name | Description |
|------|------------|-------------|
| **B1** | Turn instruction | Turn left / right |
| **B2** | Continue straight | Maintain direction |
| **B3** | Stop instruction | Pause movement |
| **B4** | Resume movement | Continue after pause |
| **B5** | Distance cue | Indicate upcoming action in steps / meters |

---

## C — Hazard & safety handling

| Code | Event name | Description |
|------|------------|-------------|
| **C1** | Minor obstacle | e.g. trash can, pole |
| **C2** | Major obstacle | e.g. construction barrier |
| **C3** | Surface warning | e.g. wet floor, uneven pavement |
| **C4** | Traffic warning | Approaching vehicle / bike |
| **C5** | Drop / curb warning | Sudden level change |
| **C6** | Emergency stop | Immediate halt required |

---

## D — Route adaptation & correction

| Code | Event name | Description |
|------|------------|-------------|
| **D1** | Off-path correction | User drifting from path |
| **D2** | Reroute (planned) | e.g. sidewalk closed ahead |
| **D3** | Reroute (sudden) | Unexpected blockage |
| **D4** | Path optimization | Suggest faster / safer option |

---

## E — Environmental awareness & description

| Code | Event name | Description |
|------|------------|-------------|
| **E1** | Landmark description | e.g. “Café on your right” |
| **E2** | Spatial layout info | e.g. “Wide sidewalk ahead” |
| **E3** | Social context info | e.g. “Crowded area” |
| **E4** | Arrival announcement | e.g. “We’ve arrived” |

---

## F — Collaboration & negotiation

| Code | Event name | Description |
|------|------------|-------------|
| **F1** | User question response | User asks clarification |
| **F2** | Preference negotiation | User wants alternate route |
| **F3** | Disagreement handling | User resists instruction |
| **F4** | Reassurance after stress | User anxious / confused |
| **F5** | Clarification / repeat | Repeat instruction |

---

## G — Proactive & optional services

| Code | Event name | Description |
|------|------------|-------------|
| **G1** | Optional suggestion | e.g. “Want to stop at store?” |
| **G2** | Efficiency suggestion | e.g. “Shortcut available” |
| **G3** | Comfort suggestion | e.g. “Quieter path available” |

---

## Machine-readable twin

Same taxonomy in YAML: [`interaction-functions-a-g.yaml`](interaction-functions-a-g.yaml).

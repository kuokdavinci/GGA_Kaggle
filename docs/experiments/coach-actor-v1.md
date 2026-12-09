# Coach + Actor v1 — local smoke milestone

## Status

The Coach/Actor implementation is now in `GGA_notebook.ipynb`. At the user's direction, it updates the main notebook directly; the prior baseline run remains in the user's Kaggle logs. The pre-change notebook is also recoverable from Git history. No baseline rerun or A/B comparison was requested. The Coach/Actor practice smoke is **not run**, so runtime behavior is not yet verified.

This host has no `/kaggle/input` or `/kaggle/working`, and Python cannot import `gga`, `kaggle_evaluation`, `transformers`, or `torch`. The Kaggle CLI is also unavailable. The game harness, Gemma 4 31B weights, and offline runtime needed for real play are therefore missing. No run results or traces are claimed below.

Local verification: `python -m unittest discover -s tests` passes 22 logic and notebook-structure checks. The notebook JSON and code cells also parse. These checks do not exercise the actual GGA game runtime or Gemma model.

## Configuration

- Main notebook: `GGA_notebook.ipynb`
- Baseline result: saved in Kaggle logs by the user; score and run details were not copied into this workspace.
- Model and offline setup: copied from the baseline, including Gemma 4 31B QAT W4A16, the local wheels and browser assets, and `GGA_SEED='0'`.
- Practice duration: 30 seconds per run.
- Games: `asteroid_capitalist`, `blarglike`, `cavebots`, and `off_line`.
- Agent interface: `Agent.step(obs, tools) -> Action`; the inference-server cell is unchanged.

The notebook play cell records one run for its selected `GAME`. For the smoke matrix below, set that value to each practice game and run the play cell once. The same kernel resources, seed, model weights, and 30-second duration should be used across all four games.

## Run matrix

`Not run` means no game was started. Latencies and outcomes are unknown, not zero. Baseline comparison rows are omitted because the user has already recorded the baseline in Kaggle logs and waived a rerun.

| Policy | Game | Duration | Turns | Action failures / refusals | Actor p50 / p95 (ms) | Coach p50 / p95 (ms) | Coach calls | Plan revisions | Exceptions / Coach timeouts | Status |
|---|---|---:|---:|---:|---|---|---:|---:|---|---|
| Coach + Actor | asteroid_capitalist | 30 s | — | — | — | — | — | — | — | Not run |
| Coach + Actor | blarglike | 30 s | — | — | — | — | — | — | — | Not run |
| Coach + Actor | cavebots | 30 s | — | — | — | — | — | — | — | Not run |
| Coach + Actor | off_line | 30 s | — | — | — | — | — | — | — | Not run |

## Measurements and gate

The practice trace records turns, actual action results, active-game failures, Actor and Coach latency in milliseconds, Coach review events, accepted plan contents, Coach calls, plan revisions, malformed Actor replies, valid executable Actor actions, and exceptions. The local summary reports Actor and Coach p50/p95 latency, action failures, refusals, Coach calls, plan revisions, accepted-plan status, and valid/malformed action counts. Plan revisions count changes after initial plan creation. Each run writes a JSONL trace and sampled frames under `/kaggle/working/gga_trace`.

The GGA practice loop provides actual tool results to the agent after each action. The competition `step(obs, tools)` interface does not provide a direct result callback, so the submitted Actor must infer repeated ineffective actions from screenshots and expected effects; it cannot report a confirmed tool refusal there.

The remaining smoke gate requires all four Coach/Actor runs to complete, an accepted Coach plan and at least one valid executable Actor action per run, traces to be saved, and no exceptions, Coach timeouts, or refused actions while a game is active. The score is not part of this smoke gate; this notebook does not read the official game score. **Gate result: pending an environment with the Kaggle harness and model inputs.**

Coach generation uses Transformers `max_time=25` seconds and rejects a Coach response if total Coach latency exceeds that limit. Transformers checks this stopping criterion after a generation pass, so elapsed time can exceed the limit by the duration of the current pass ([implementation](https://github.com/huggingface/transformers/blob/main/src/transformers/generation/stopping_criteria.py)). The practice run must confirm actual timeout and decision latency behavior.

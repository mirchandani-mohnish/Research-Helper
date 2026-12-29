# ResearchHelper

An assistant that processes machine learning experiment results, compares them with a baseline, and answers questions about them, citing the files it used.

> **Status: design stage.** This README is the design document. Nothing below is finished unless it is ticked in the [roadmap](#roadmap).

## The problem

Each experiment produces settings, metrics and plots. As runs pile up, it gets hard to remember which ones were evaluated, what changed between them, and whether a result really beat the baseline.

ResearchHelper is meant to handle that bookkeeping. You ask in plain language:

- "Process the new runs."
- "How did run_012 do against the baseline?"
- "Which settings gave the best F1 score?"
- "What changed between run_012 and run_014?"

## How it works

```mermaid
flowchart LR
    U[User] -->|question| A[Agent loop]
    A <-->|messages and tool requests| M[Model on Microsoft Foundry]
    A -->|runs the requested tool| T[Python tools]
    T <--> R[(Run folders)]
    T --> E[Evaluation script]
    E --> R
    A -->|draft summary| H{User approves?}
    H -->|yes| R
    A -->|answer with sources| U
```

1. The user asks a question.
2. The model chooses a tool from a fixed list.
3. Python checks the request, runs the tool and returns the result.
4. The model requests another tool or writes an answer that cites its sources.

### Who does what

| The model | Python code |
|---|---|
| Understands the question | Finds and reads run files |
| Chooses which tool to use | Checks that a run is complete |
| Explains results in plain language | Runs the evaluation script and creates plots |
| Drafts summaries | Calculates every metric and difference |
| Says when the answer is not in the data | Asks for approval and saves files |

**Main rule:** the model never calculates a metric or writes its own shell commands. Numbers come from Python, and the model explains them.

## Tools

| Tool | Purpose | Writes files? |
|---|---|---|
| `list_runs()` | List runs and their status | No |
| `check_run(run_id)` | Find missing files, missing seeds and invalid values | No |
| `compare_to_baseline(run_id)` | Calculate the difference for each metric | No |
| `compare_runs(run_a, run_b)` | Show differences in settings and metrics | No |
| `process_run(run_id)` | Run the evaluation script and create plots | Yes, inside that run's folder |
| `save_summary(run_id, text)` | Save a written summary | Yes, only after approval |

## Data layout

This is the initial format. It may change once the evaluation script is connected.

```text
runs/
  run_012/
    metadata.json   # run ID, machine, seed, settings, commit, status
    metrics.json    # final numbers
    plots/          # created by the evaluation script
    summary.md      # saved after approval
```

The project is developed with made-up runs, so the repository contains no real research data.

## Technology

| Part | Choice | Reason |
|---|---|---|
| Language | Python | Same language as the experiment scripts |
| Model hosting | Microsoft Foundry | Hosted models with Azure sign-in |
| Model | A small model with tool calling (`gpt-5-mini` planned) | The agent depends on tool calling |
| Agent loop | Plain Python first, LangGraph later | Learn the basics before adding a framework |
| Tests | pytest | Tools can be tested without calling a model |

## Safety

- Only tools on the fixed list can run.
- Run IDs are checked, so tools cannot reach files outside the runs folder.
- Existing summaries are never overwritten.
- Summaries are saved only after the user approves them.
- Endpoints, keys and real data stay out of Git.
- Tool results are sent to a cloud model, so real data is used only where its owners allow it.

## Evaluation

- **Tools:** pytest checks them against made-up runs with known answers.
- **Agent:** a set of 20 questions, including 4 or 5 that cannot be answered from the data.

The agent evaluation measures whether it chose the right tool, gave the right numbers, cited the right file, and declined when the answer was missing. Results will be added here.

## Roadmap

### Version 1: ask about runs
- [ ] Deploy a model that supports tool calling
- [ ] Create made-up runs, including a baseline and a broken run
- [ ] Write and test `list_runs`
- [ ] Build the agent loop with that one tool
- [ ] Add `check_run` and `compare_to_baseline`
- [ ] Add `save_summary` with approval
- [ ] Run the evaluation and publish the results

### Version 2: process runs
- [ ] Add `process_run` using the evaluation script
- [ ] Add `compare_runs`
- [ ] Warn when an improvement is within the variation between seeds
- [ ] Rebuild the loop in LangGraph

### Later
- [ ] Read runs from a OneDrive folder
- [ ] Check for new runs on a schedule
- [ ] Create a weekly digest
- [ ] Answer questions about project documents
- [ ] Add tracing

## Out of scope

Starting training or tuning jobs, editing experiment code, literature search, and writing thesis text.

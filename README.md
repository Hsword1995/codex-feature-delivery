# codex-feature-delivery

English · [简体中文](README.zh-CN.md)

Agree on the scope and stopping point for a change in one Codex chat, then verify the result with checks you can rerun. The three snapshots below use the same fictional order with a CNY 100 subtotal and a CNY 3 fee.

| Checkout total | Payment request amount (fen) | Review result |
| --- | --- | --- |
| CNY 103 (`demo-base`, total only) | 10300 | Baseline confirmed |
| CNY 103 (`demo-candidate`, fee itemized) | 10600 | Failed. The simulated payment includes the fee twice. |
| CNY 103 (`demo-fixed`, fee itemized) | 10300 | Passed. All four local tests pass. |

> $feature-delivery Show the fee as a separate line on the checkout confirmation page. Keep the order total and payment request amount the same. Stop after local verification and show me the plan first.

[Install the skill](#install-the-skill) · [Replay the example](#replay-the-example)

## Install the skill

Run the command for your platform from the root of the cloned repository. If a skill with the same name is already installed, check before replacing it.

macOS / Linux

```bash
mkdir -p "$HOME/.agents/skills" && cp -R skills/feature-delivery "$HOME/.agents/skills/"
```

Windows PowerShell

```powershell
New-Item -ItemType Directory -Force "$HOME/.agents/skills" | Out-Null; Copy-Item -Recurse "skills/feature-delivery" "$HOME/.agents/skills/"
```

Open a new Codex chat in your project and try the example above. “Plan only” ends with the plan. “Show me the plan first” waits for approval. For a small, reproducible issue with clear scope, you can ask Codex to fix it directly and verify it locally. [Codex Skills documentation](https://developers.openai.com/codex/skills)

## Replay the example

You need Git and Python 3. The tests use the standard library and a local payment simulation. Run these commands from the repository root. The worktrees go in empty sibling directories. Use `python3` if that is how your system exposes Python 3.

```bash
git worktree add --detach ../checkout-candidate demo-candidate
git worktree add --detach ../checkout-fixed demo-fixed
python -m unittest discover -s ../checkout-candidate/examples/checkout -v
python -m unittest discover -s ../checkout-fixed/examples/checkout -v
```

The candidate exits with code 1. Only the assertion for the payment request with a nonzero fee fails. The fixed snapshot exits with code 0. The candidate bug was deliberately introduced for the demo. [Walkthrough and observed results (Chinese)](examples/checkout/WALKTHROUGH.md)

## How review works

You decide the business rules, the scope of authorized changes, and where Codex stops. The confirmation page can show the correct total while the payment request carries a different amount. The reviewer checks the generated request directly. When a check fails, the implementer uses the same input to fix the issue and rerun the affected checks.

When implementation and review happen in one session, the delivery record identifies it as a same-session review. If you require independent review and no independent reviewer is available, delivery stops at “Awaiting independent review.” [Behavior scenarios and observed results (Chinese)](evals/scenarios.md)

## Workflow

```mermaid
flowchart TD
    start["Invoke $feature-delivery"]
    base["A locates the entry point and records a baseline"]
    mode{"What did the user authorize?"}
    only["Deliver the plan and acceptance criteria, then stop"]
    plan["Present the plan and wait for approval"]
    route{"Dual-model delivery requested?"}
    config{"Two distinct models and supported settings?"}
    blocked["Stop before coding and explain what is needed"]
    assign["A hands the approved scope to B and keeps B’s session ID"]
    normal["Main session implements or delegates to one authorized implementer"]
    unknown{"Any uncertainty that could affect correctness?"}
    probe["Implementer tests a hypothesis and acts on the output"]
    build["Implement, test, and report the diff and evidence"]
    review["Reviewer checks the diff and what the evidence covers"]
    challenge["Reviewer personally tests an input that could disprove the result"]
    result{"What did acceptance checks show?"}
    feedback["Send input, expected result, and actual result to the same implementer"]
    fix["Original implementer fixes the issue"]
    retest["Reviewer reruns the failed input and affected tests"]
    deliver["Report pass, fail, or unverified with evidence at the agreed stopping point"]
    start --> base
    base --> mode
    mode -->|"Plan only"| only
    mode -->|"Plan first"| plan
    plan -->|"Approved"| route
    mode -->|"Implementation authorized"| route
    route -->|"Yes"| config
    route -->|"No"| normal
    config -->|"Unavailable or launch failed"| blocked
    config -->|"Ready"| assign
    assign --> unknown
    normal --> unknown
    unknown -->|"Yes"| probe
    unknown -->|"No"| build
    probe --> build
    build --> review
    review --> challenge
    challenge --> result
    result -->|"Repairable mismatch"| feedback
    feedback --> fix
    fix --> retest
    retest --> result
    result -->|"Checks pass or remaining checks are blocked"| deliver
```

In dual-model mode, B implements and A reviews and runs the acceptance checks. Changes to business rules or approved scope go back to the user. A same-session review is labeled as such. If independent review is required and unavailable, delivery stops at “Awaiting independent review.”

## Dual-model delivery

Choose the model and reasoning effort for the main session (A) in your client. Include your choices for the coding subagent (B) in the invocation. For a host that supports these settings, you could use:

> $feature-delivery Dual-model delivery. Use the current session with gpt-6.2-astra at high reasoning effort for A and gpt-6.2-sol at medium reasoning effort for B. Show me the plan first. Itemize the checkout fee and preserve the order total and payment request amount.

This mode requires different models. A plans, reviews the diff, and reruns the acceptance checks. B writes the code and handles rework. If the host cannot use a requested model or apply the specified reasoning effort, the workflow stops before coding. Small fixes can still use the regular workflow.

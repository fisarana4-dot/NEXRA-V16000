# NEXRA V16000

**Evidence-First Decision Intelligence**

> **Mathematics Decides. AI Explains. Humans Govern.**

NEXRA V16000 is an evolving decision-intelligence and decision-engineering project. Its central goal is to turn data and machine-generated analysis into decisions that can be inspected, tested, governed, and reviewed by humans.

**Core principle:** Evidence → Reasoning → Governance

## Project vision

Many software systems produce scores, predictions, or recommendations without making it easy to inspect the evidence behind them. NEXRA is being developed around a different standard:

- Evidence should be traceable and reviewable.
- Calculations and deterministic rules should be distinguishable from AI-generated explanations.
- High-impact actions should have explicit controls and human oversight.
- Tests and CI results should support claims about system behaviour.
- Unknown, incomplete, or unverified results should be labelled honestly.

NEXRA is an engineering project under active development. The presence of a module or test does not, by itself, mean that the complete system is production-ready.

## Areas of development

The repository contains work across several related engineering areas. The exact capabilities and maturity of each area depend on its implementation and current verification status.

- **Decision intelligence:** structured analysis, decision support, and reasoning workflows.
- **AI and agent systems:** routing, research workflows, agent harnesses, and controlled execution.
- **Evidence and audit:** evidence records, snapshots, audit cases, and traceability.
- **Governance and safety:** approval gates, risk controls, and human review for sensitive actions.
- **Market and trading research:** market structure, volume-based analysis, indicators, and research/backtesting utilities.
- **APIs and integrations:** application interfaces and Model Context Protocol (MCP) related components.
- **Cloud engineering:** infrastructure and CI validation workflows.

## Engineering principles

1. **Evidence before claims** — important statements should be supported by reproducible results.
2. **Deterministic core** — use explicit rules and calculations where outcomes need to be predictable.
3. **AI as an assistant** — AI can explain, summarize, and help investigate; it does not automatically become the authority.
4. **Human governance** — people retain control over consequential actions.
5. **Honest status reporting** — distinguish implemented, tested, partially tested, and unverified work.
6. **Continuous verification** — use automated tests and review failures rather than hiding them.

## Repository structure

The codebase is large and continues to evolve. Important top-level areas include:

| Path | Purpose |
| --- | --- |
| `app/` | Application code and interfaces |
| `agent/` | Agent-related components |
| `brain/` | Reasoning, routing, and control components |
| `control_plane/` | Orchestration and control-plane components |
| `proof_engine/` | Proof and validation-related components |
| `tests/` | Automated test suite |
| `.github/workflows/` | GitHub Actions workflows |
| `tradingview/` | TradingView-related research and integration files |
| `v16000/` | NEXRA V16000 project components |

For the current detailed inventory, see [PROJECT_INDEX.txt](PROJECT_INDEX.txt). For project checkpoints and engineering evidence, see [MVP_CHECKPOINT.txt](MVP_CHECKPOINT.txt), [PROOF_AND_BUG_STATUS.md](PROOF_AND_BUG_STATUS.md), and [MASTER_STATUS.md](MASTER_STATUS.md). These historical status documents may not reflect the latest CI run; use GitHub Actions for current results.

## Verification and tests

The project uses **pytest** and GitHub Actions for automated verification.

### Run the CI test command locally

From the repository root, after installing the dependencies listed in `requirements.ci.txt`:

```bash
pip install -r requirements.ci.txt
PYTHONPATH=. pytest tests/ -o addopts=--import-mode=importlib
```

The GitHub Actions test workflow is defined in [`.github/workflows/tests.yml`](.github/workflows/tests.yml).

**Test counts are intentionally not hard-coded in this README.** They can change as tests are added, removed, or corrected. Check the latest completed workflow run and its logs before quoting a pass count. A successful workflow is evidence for that specific commit and test command; it is not proof that every feature is complete or production-ready.

[View GitHub Actions](https://github.com/fisarana4-dot/NEXRA-V16000/actions)

## Current development status

NEXRA V16000 is under active development. Features, interfaces, integrations, and verification coverage may change. Some components may be experimental, incomplete, or dependent on external services and environment-specific configuration.

Known limitations and outstanding issues should be tracked in the project's proof and bug-status records. Do not treat a planned capability as an implemented capability, or a local result as a CI result.

## Responsible use

- Review evidence and assumptions before relying on an output.
- Do not use experimental trading or market-research components as a guarantee of profit.
- Keep credentials, API keys, private data, and other secrets out of source control.
- Require appropriate human review before consequential or irreversible actions.
- Validate the exact commit, environment, and test results relevant to any deployment.

## Getting started

1. Open the repository and review the project inventory and status documents.
2. Review the CI dependency file and workflow before setting up a development environment.
3. Run the test command above in a suitable Python environment.
4. Inspect the relevant module and its tests before relying on a feature.
5. Check GitHub Actions for the latest verification result.

This README is an orientation guide, not a substitute for module-specific documentation or deployment instructions.

## Project

**NEXRA V16000**  
Founder: **Asif Rana**

Website: https://fisarana4-dot.github.io/NEXRA-V16000/  
Repository: https://github.com/fisarana4-dot/NEXRA-V16000

---

*No AI claim without machine evidence.*

<div align="center">

# 🧭 prior-art

Prior-art scouting, multi-source cross-checking, dependency vetting, and build-vs-adopt decision audits.

[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)](https://github.com/cycliclab/prior-art)
[![Skills](https://skills.sh/b/cycliclab/prior-art)](https://skills.sh/cycliclab/prior-art/prior-art)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/cycliclab/prior-art/pulls)

**[English](README.md) · [简体中文](README-zh.md)**

</div>

**prior-art prevents "unresearched reinventing the wheel" and "sunk-cost rationalization"** — proactively scouting community solutions, vetting dependencies, and executing a structured `Adopt / Wrap / Port / Build` verdict before building non-trivial components or introducing new architectures.

---

## Highlights

- **Dual-Mode Operation**:
  - **Pre-Build Mode**: Scout community best practices and established libraries before writing code.
  - **Retroactive Audit Mode**: Enforce an **Anti-Sunk-Cost** review if a draft was produced without thorough research, treating the current draft as just another candidate for unbiased comparison.
- **Ladder 1–5 Short-Circuit Gate**: Screens 5 local levels (No-need, Repo-existing, Standard-library, OS-native, Installed-dependencies) before searching externally to avoid redundant effort.
- **Bilingual Multi-Channel Cross-Validation**: Spans English and Chinese technical communities (GitHub, StackOverflow, Reddit, Hacker News, Juejin, Zhihu, V2EX, CSDN). Mandates at least 2 independent high-confidence sources.
- **Pure Standard-Library Dependency Vetting**: Includes `scripts/vet_repo.py` to inspect GitHub repos, PyPI packages, and npm packages for activity, last commit/release, archival status, and licensing without external packages.
- **Four-State Verdict Contract**: Concludes strictly with `Adopt`, `Wrap`, `Port`, or `Build`, supported by a structured comparison matrix and clear migration/implementation steps.

---

## 5-Step Pipeline

```mermaid
flowchart TD
    A[Requirement / Tech Evaluation] --> B[Step 1: Ladder 1-5 Local Capacity Gate]
    B -->|Found Locally / Native| C[Short-circuit and reuse existing capacity]
    B -->|External Research Needed| D[Step 2: Bilingual Multi-Channel Search]
    D --> E[Step 3: vet_repo.py Maturity Vetting & Elimination]
    E --> F[Step 4: Four-State Verdict Adopt / Wrap / Port / Build]
    F --> G[Step 5: Structured Matrix & Migration Delivery]
```

### 1. Local Capacity Short-Circuit (Ladder 1–5)
1. **No-need**: Is the requirement fundamentally redundant?
2. **Repo-existing**: Does the repository already provide a similar module?
3. **Standard-library**: Is this natively supported by the target language runtime?
4. **OS/Platform-native**: Is there built-in support in Linux/WSL2/CLI tools?
5. **Installed-dependencies**: Do locked dependencies (`package.json`, `pyproject.toml`, `Cargo.toml`, etc.) already cover it?

### 2. Bilingual Search & Cross-Validation
- Queries primary sources across both English and Chinese engineering channels.
- Requires verifying API contracts via Context7 or official source code rather than relying on stale blogs or model memory.

### 3. Objective Metadata Vetting
Inspect repository health and activity:
```bash
python3 <skill-dir>/scripts/vet_repo.py gh:owner/repo pypi:pkg npm:pkg
```

### 4. Four-State Verdict
- **`Adopt`**: Directly adopt a mature library (confirm with user if introducing heavy net-new dependencies).
- **`Wrap`**: Write a thin adapter on top of an existing library or CLI tool.
- **`Port`**: Extract core concepts or algorithms and implement a minimal zero-dependency variant.
- **`Build`**: Develop from scratch only when all alternatives fail, with explicit disqualification rationale.

### 5. Structured Contract
Delivers local gate evaluation, candidate comparison matrix, verdict, and actionable trade-offs.

---

## Directory Structure

```text
prior-art/
├── .gitignore
├── LICENSE
├── README.md
├── README-zh.md
├── skills/
│   └── prior-art/
│       ├── SKILL.md                 # Core skill instructions
│       ├── references/
│       │   └── search-channels.md   # Search strategy & channel matrix
│       └── scripts/
│           └── vet_repo.py          # Metadata vetting tool for GitHub / PyPI / npm
└── evals/
    ├── trigger-eval-set.json        # Trigger evaluation query set
    ├── run_self_test.sh             # Regression and self-test harness
    └── scripts/
        └── verify_scripts.py        # Functional verification tests
```

---

## Self-Test & Verification

Run the automated test harness from the repository root:

```bash
bash evals/run_self_test.sh
```

---

## License

This project is licensed under the [MIT License](LICENSE).

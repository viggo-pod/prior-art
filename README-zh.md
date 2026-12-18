<div align="center">

# 🧭 prior-art

技术方案侦察、多源交叉验证、依赖客观体检与采纳裁决技能。

[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)](https://github.com/viggo-pod/prior-art)
[![Skills](https://skills.sh/b/viggo-pod/prior-art)](https://skills.sh/viggo-pod/prior-art/prior-art)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/viggo-pod/prior-art/pulls)

**[简体中文](README-zh.md) · [English](README.md)**

</div>

**prior-art 致力于消除“未调研直接手写”与“沉没成本合理化”缺陷** —— 在实现非平凡技术模块、引入新依赖或设计陌生架构前，提供开源/社区成熟方案检索、候选筛选与 `Adopt / Wrap / Port / Build` 结构化裁决闭环。

---

## 核心特性

- **双模式运行**：
  - **前置侦察模式（Pre-Build）**：在动手编码或选型前，先行侦察社区成熟经验与现成轮子。
  - **事后补跑审计模式（Retroactive Audit）**：当发现已在未充分调研情况下产出方案或草稿时，启动**抗沉没成本（Anti-Sunk-Cost）**审计，将现有草稿视为候选方案之一参与盲评与替换评估。
- **Ladder 1–5 排空门控**：在对外检索前先进行 5 级本地排查（不必建、仓库已有、标准库、平台原生、已装依赖），命中即短路，杜绝无谓外搜。
- **双语多通道交叉印证**：打通 GitHub、StackOverflow、Reddit、Hacker News 与中文工程社区（掘金、知乎、V2EX、CSDN 等），拒绝单一信源臆测，强制要求不少于 2 个独立高信源验证。
- **纯标准库客观元数据体检**：自带 `scripts/vet_repo.py` 脚本，无需第三方依赖即可快速获取 GitHub 仓库、PyPI 包与 npm 包的活性、更新间隔、归档状态与 License。
- **四态决策闭环契约**：明确输出 `Adopt`（直接采纳）、`Wrap`（胶水封装）、`Port`（算法/思路移植）、`Build`（必要自研），并提供结构化对比矩阵与迁移落地方案。

---

## 5 步执行流水线

```mermaid
flowchart TD
    A[需求触发 / 技术选型] --> B[Step 1: Ladder 1-5 本地能力排空]
    B -->|命中已有/原生| C[短路终止并复用已有能力]
    B -->|需要外部方案| D[Step 2: 双语多通道检索与交叉印证]
    D --> E[Step 3: vet_repo.py 成熟度体检与淘汰]
    E --> F[Step 4: 四态裁决 Adopt / Wrap / Port / Build]
    F --> G[Step 5: 结构化矩阵与迁移方案交付]
```

### 1. 本地能力排空门控（Ladder 1–5）
1. **不必建**：该需求本身是否冗余；
2. **仓库已有**：当前代码库中是否已有相同或类似工具模块；
3. **标准库**：目标语言运行时标准库是否已原生支持；
4. **平台原生**：操作系统或命令行环境是否已内置；
5. **已装依赖**：项目清单（`package.json`、`pyproject.toml`、`Cargo.toml` 等）已锁定的依赖是否覆盖。

### 2. 双语检索与交叉印证
- 优先调用检索工具，深度挖掘中英文高信源。
- 拒绝仅凭训练记忆，第三方 API 需通过 Context7 或官方源码进行真实接口核验。

### 3. 客观元数据体检
运行体检脚本拉取实时状态：
```bash
python3 <skill-dir>/scripts/vet_repo.py gh:owner/repo pypi:pkg npm:pkg
```

### 4. 四态裁决
- **`Adopt`**：直接引入成熟稳定依赖（大体积/净新增依赖需用户确认）；
- **`Wrap`**：仅编写薄适配层对接现有 CLI 或库；
- **`Port`**：汲取成熟方案算法与核心设计，自研最小零依赖实现；
- **`Build`**：当且仅当现有方案均不合格时自研，且必须说明客观淘汰理由。

### 5. 结构化交付
交付内容包括检索排空说明、候选横向对比矩阵、四态裁决结论与待确认选项。

---

## 目录结构

```text
prior-art/
├── .gitignore
├── LICENSE
├── README.md
├── README-zh.md
├── skills/
│   └── prior-art/
│       ├── SKILL.md                 # 核心技能规程
│       ├── references/
│       │   └── search-channels.md   # 检索渠道与反查策略指南
│       └── scripts/
│           └── vet_repo.py          # GitHub / PyPI / npm 客观指标体检工具
└── evals/
    ├── trigger-eval-set.json        # 意图触发评测集
    ├── run_self_test.sh             # 自动化回归自测脚本
    └── scripts/
        └── verify_scripts.py        # 脚本功能点测试
```

---

## 验证与自测

在仓库根目录下运行自动化自测工具：

```bash
bash evals/run_self_test.sh
```

---

## 开源协议

本项目采用 [MIT License](LICENSE) 授权。

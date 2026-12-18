# Prior-Art 检索通道与查询构造指南

本文件仅在需要设计跨渠道检索词或梳理复杂技术选型矩阵时按需加载。

## 1. 工具调用顺序

1. **网络检索**：首选 `anysearch`；若工具不可用、报错或返回明显不足，立即降级到 `search_web`。
2. **API / 版本核验**：候选库确定后，使用 `Context7`（`resolve-library-id` → `query-docs`）或读取已安装包源码核对当前版本的真实接口，禁止沿用过期博客写法。
3. **客观元数据体检**：使用 `scripts/vet_repo.py` 查验 GitHub / PyPI / npm 实时指标，不要在回答中凭记忆估算 Star 数、发布日期或 License。

## 2. 双语检索通道矩阵

| 通道类别 | 适用问题类型 | 推荐检索构造词示例 | 重点排查信号 |
| :--- | :--- | :--- | :--- |
| **GitHub** | 成熟开源库、CLI 工具、参考实现 | `site:github.com <domain> <lang> lightweight OR minimal` | 最近 12 个月提交、Issues 中 unresolved bug、依赖树大小、Release 频率 |
| **StackOverflow / GitHub Discussions** | 具体边界报错、标准做法对比、替代库讨论 | `<problem> best practice OR alternative <lang>` | 高票回答的发布年份（警惕 5 年前的过时答案）、评论区反例 |
| **Reddit / Hacker News** | 真实生产口碑、踩坑劝退、架构对比 | `site:reddit.com OR site:news.ycombinator.com <libA> vs <libB>` | 长期运维痛点、内存/性能瓶颈、维护者跑路/分叉历史 |
| **中文工程社区（掘金/知乎/V2EX/CSDN/大厂博客）** | 国内生态工具、WSL2/Windows 兼容、中间件调优、中文处理 | `<问题关键词> 选型 对比 踩坑 掘金 OR 知乎 OR V2EX` | 实际生产落地细节、环境兼容补丁、版本升级破坏性变更 |
| **官方包仓库与文档** | 确定最新稳定版本、废弃声明、传递依赖 | PyPI / npm / crates.io / pkg.go.dev | `deprecated` 标记、Python/Node 最低版本要求、wheel/原生编译依赖 |

## 3. 检索查询设计原则

- **问题抽象化**：搜“机制”而不只搜“业务名词”（例如搜 `python file lock cross platform advisory` 而非只搜 `my script lock`）。
- **反向排雷查询**：对锁定的第一候选，追加一轮 `<candidate> issues OR limitations OR alternative OR deprecated` 检索，专门挖掘反面证据。
- **时效锚定**：对于前端、AI SDK、CLI 工具等高频演进生态，在检索词中加入近两年年份范围或筛选近期讨论，避免被旧时代最佳实践误导。

## 4. 常见反模式

- **只搜到一篇博客就停**：博客可能仅适用于旧版本或作者特定环境，必须至少经官方仓库/另一独立社区贴交叉验证。
- **忽略传递依赖爆炸**：表面一行 `pip install` / `npm install`，底层可能拉入几十个包或需要系统编译器；对比时必须列出体量代价。
- **把 Demo 当生产方案**：Star 极少（如 < 50）或长期未更新的个人 PoC 仓库，只适合 `Port` 借鉴思路，不应直接 `Adopt` 为项目强依赖。

# Tianshu Benchmark（天枢系列产品公开评测仓库）

本仓库统一归档 **天枢（Tianshu）系列产品** 的标准化评测报告、结构化计分总账、纯数值 Token 计量账本、官方 Verifier 判分证据与一键复算脚本。

首批公开评测记录以 **天枢 IDE（Tianshu IDE）Beta** 为起点，后续天枢其他产品线及新版本的评测将按统一目录规范持续收录在本仓库中。

---

## 评测总览

| 产品线 | 版本 | 评测基准 | 模型与配置 | 合并成绩 | 每次通行费（对齐口径） | 每次通行耗时 | 入口 |
|---|---|---|---|---:|---:|---:|---|
| **天枢 IDE（Tianshu IDE）** | **Beta** | FrontierHarness Eval v1.1（62 题 × 4 轮） | DeepSeek-V4.1-Flash-1017（reasoning max） | **161/248（64.9%）** | **$0.173095**（Baseten 标价重算） | **19 分 33 秒** | [查看完整报告](tianshu-ide/beta/frontierharness-v1.1-deepseek-v4.1-flash-1017/README.md) |

> 注：上述名次对照为将四轮合并成绩插入公开分榜快照（`1xhh2cu`）的暂列结果，不代表 `frontierharness.org` 官方榜更新；推理实际调用官方 DeepSeek API（峰谷价参照每次通行费 `$0.090787`），并按 Baseten 标价逐条请求重算以便横比。

---

## 多产品目录规范

仓库采用 **`<product>/<release-track>/<benchmark-model>/`** 三级结构，方便后续接入天枢系列其他产品、版本与基准套件：

```text
Tianshu-benchmark/
├── README.md                                  # 本总览与多产品导航
├── POLICY.md                                  # 统一计分纪律、闭源公开边界与复核标准
└── tianshu-ide/                               # 产品线：天枢 IDE（后续新产品并列新增目录）
    ├── README.md                              # 产品线各版本汇总索引
    └── beta/                                  # 版本线：Beta（后续 v1.0 / v1.1 等并列新增）
        ├── README.md                          # 当前版本评测索引
        └── frontierharness-v1.1-deepseek-v4.1-flash-1017/
            ├── README.md                      # 主报告（161/248 = 64.9%）
            ├── METHODOLOGY.md                 # 口径与闭源公开范围说明
            ├── KERNELS.json                   # 内核短 ID 与 SHA-256 指纹（不含内核包）
            ├── data/                          # summary.json / CSV / JSON / 纯数值 request_metrics.jsonl
            ├── verifiers/                     # 官方 verifier 判分证据（已脱敏）
            ├── scripts/recompute.py           # 零依赖独立复算脚本
            └── SHA256SUMS                     # 本次评测包全部文件校验和
```

后续新增其他天枢产品（如 CLI、独立 Agent、新模型适配等）时，只需在仓库根目录新增对应 `<product>/` 目录并遵循同等白名单与零泄露门禁标准即可。

---

## 独立复算验证

每一组评测记录都自带零依赖 Python 复算脚本与 `SHA256SUMS`。以首批 **天枢 IDE Beta · FrontierHarness Eval v1.1** 为例：

```bash
python3 tianshu-ide/beta/frontierharness-v1.1-deepseek-v4.1-flash-1017/scripts/recompute.py
```

脚本会自动校验 `SHA256SUMS`、逐条核对 `request_metrics.jsonl` 与 `trials_248.csv` 的 Token 总量，并重新计算通过率、overall、缓存命中率（98.84%）、Baseten/DeepSeek 费用与耗时。

---

## 闭源与数据公开政策

天枢系列部分产品为闭源商业/测试软件。本仓库严格遵循 **白名单最小必要公开原则**（详见 [POLICY.md](POLICY.md)）：

- **公开**：统一口径汇总与逐题/逐次总账、纯数值 Token 计量账本、官方 verifier 判分输出、内核构建 SHA-256 指纹与独立复算脚本。
- **不公开**：闭源源码/二进制/Sourcemap、System Prompt、Tool Schema、原始对话正文、内部运行态调试日志、本机路径与 API 凭据。

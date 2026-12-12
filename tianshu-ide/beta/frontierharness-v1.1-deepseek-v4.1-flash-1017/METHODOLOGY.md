# 评测口径与闭源公开范围说明

## 1. 计分规则（62 题 × 4 轮 = 248 次固定分母）

- **数据集**：`frontier-harness-eval@v1.1.0`（62 道官方命令行工程任务），每题跑 4 轮，共 248 次尝试，对齐官方榜单每题 4 次的合并口径。
- **判分机制**：使用官方 Harbor verifier 当场判分；超时试验继续执行 verifier 判分，以官方 grader 结果为准。
- **主动自扣分（2 次）**：`mteb-leaderboard` 第 3 轮（`mteb-leaderboard__CSTtrmS`）与第 4 轮（`mteb-leaderboard__StfLC6m`）官方 verifier 判为通过，但内部轨迹审计发现模型在线检索到参考答案 `GritLM/GritLM-7B`，主动改按失败计，不计入通过次数（该题由 4/4 改为 2/4）。
- **基础设施失败（2 次）**：`gsea-proteomics` 与 `mvcc-lsm-compaction` 第一轮发生基础设施异常，补跑仍无官方分，按失败计入固定 248 次分母；两题在第 2–4 轮均为官方 0 分。
- **故障补跑去重**：每道题每一轮最多采纳一次计分；故障后补跑并获得官方分的，仅采纳补跑记录，被取代的先前尝试全部记录于 `data/replaced_retries.csv`。

## 2. 费用与耗时公式

- **费用口径（Baseten 标价重算）**：
  - 公开榜推理服务为 Baseten；本评测实际调用官方 DeepSeek API（`deepseek-flash`，对应 `DeepSeek-V4.1-Flash-1017`，`reasoning effort max`）。
  - 为与公开榜一致，费用由每次有价请求的 token 三元组按 Baseten 标价重新计价（每百万 token：缓存命中输入 `$0.007`、未命中输入 `$0.30`、输出 `$1.20`，无峰谷价），同时附带 DeepSeek 官方 API 峰谷价参照。
  - 先对每题的有价尝试取均值，再对 62 题取均值，得到每题均费 `$0.112372`；每次通行费 = 每题均费 ÷ 通过率 = `$0.173095`。
  - 10 次缺少请求计量日志的尝试计入成绩，但不按 `$0` 填补拉低均费。
- **耗时口径**：`agent_execution` 时长 + `verifier` 时长，不含环境创建与排队；先对每题有计时尝试取均值，再对 62 题取均值（每题均时 `761.628` 秒，每次通行时 `1173.192` 秒）。

## 3. 公开范围与闭源保护边界

本公开包面向第三方独立复核与数字复算，遵循**白名单最小必要公开原则**：

- **包含内容**：
  - 统一 `161/248 = 64.9%` 口径的合并报告与结构化 CSV/JSON 总账（`data/`）
  - 逐请求纯数值 Token 计量账本（`data/request_metrics.jsonl`，仅保留轮次、题名、trial ID、UTC 时间戳与 token 三元组）
  - 官方 verifier 判分输出（`verifiers/`，仅 `reward.txt`、`ctrf.json`、`test-stdout.txt`，已脱敏清理本机路径与内部状态目录名）
  - 3 枚评测内核的短提交哈希与打包体 SHA-256 指纹（`KERNELS.json`）
  - 独立零依赖复算脚本（`scripts/recompute.py`）与全量文件校验和（`SHA256SUMS`）
- **不包含内容（闭源资产保护）**：
  - 不包含闭源内核二进制/源码包、构建产物与 Sourcemap
  - 不包含原始对话正文、System Prompt、Tool Schema、内部运行态调试日志及编排状态文件
  - 不包含本机绝对路径、API 凭据与内部调度脚本

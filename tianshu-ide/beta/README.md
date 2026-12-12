# 天枢 IDE（Tianshu IDE）Beta 评测汇总

本目录收录 **天枢 IDE Beta** 阶段的首批公开评测数据。

## 评测套件

| 基准套件 | 模型 | 尝试总数 | 通过率 / overall | 每题均费（Baseten） | 每次通行费（Baseten） | 每题均时 | 每次通行时 | 目录 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| FrontierHarness Eval v1.1 | DeepSeek-V4.1-Flash-1017（reasoning max） | 248（62 × 4） | **64.9%**（161/248） | $0.112372 | **$0.173095** | 12 分 42 秒 | **19 分 33 秒** | [frontierharness-v1.1-deepseek-v4.1-flash-1017/](frontierharness-v1.1-deepseek-v4.1-flash-1017/README.md) |

## 快速复核

```bash
python3 frontierharness-v1.1-deepseek-v4.1-flash-1017/scripts/recompute.py
```

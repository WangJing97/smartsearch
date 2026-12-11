---
kind: issue
title: "接入 Parallel Web Search"
type: ff
status: closed
created: 2026-12-11
---

# 接入 Parallel Web Search

- 改动。用 Parallel 的 `POST /v1/search` 查找网页，将网址、标题、发布日期和 Markdown 摘录映射到现有来源结构。配置 `PARALLEL_API_KEY` 后，网页搜索渠道可参与 Jev 和本地选路，也可用 `--providers parallel` 指定。CLI 向导、本地配置页和桌面协议共用现有密钥管理与连通性检查。
- 验证。用 HTTP 模拟验证只有 Parallel 时的自动搜索、来源字段、测试草稿、无结果响应、鉴权失败和密钥脱敏。Windows 全量测试 1494 项通过、19 项跳过，已验证从本地源码安装 CLI 和探测桌面协议。真实 Parallel 搜索需使用有效密钥验证。
- codestable。已在 `spec/index.md` 的能力表登记 Parallel 网页搜索。

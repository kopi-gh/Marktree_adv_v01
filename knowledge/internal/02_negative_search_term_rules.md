---
title: Negative Search Term Decision Rules
source_type: mixed
official_source_names:
  - Amazon Ads - Targeting with Sponsored Products
  - Amazon Ads - Search term report for Sponsored Products
last_reviewed: 2026-07-27
applies_to:
  - sponsored_products
topic:
  - negative_keywords
  - search_terms
  - campaign_optimization
automation_level: recommendation_only
internal_interpretation: true
---

# 什么情况下可以考虑否定 Search Term

## 1. Negative Targeting 的目的

Negative Targeting 用于阻止广告继续匹配不符合 Campaign 目标的搜索词、商品或品牌，从而减少无效点击和不必要的广告支出。

第一版系统只生成 Negative Candidate，不自动执行否定。

## 2. 情况一：Search Term 与商品明显不相关

示例：销售 Bucket Lid Mouse Trap，但匹配到：

```text
electronic mouse toy for cats
computer mouse cover
mouse pad
```

可以较早考虑否定的条件：

- Search Term 与商品用途明显不一致
- Search Term 代表另一类产品
- 不存在合理的购买意图重叠
- 否定后不太可能误伤相关长尾词

推荐输出：

```yaml
recommendation: negative_candidate
negative_match_type: exact
confidence: high
reason: "The search intent is unrelated to the advertised product."
```

默认优先 Negative Exact，而不是 Negative Phrase。

## 3. 情况二：有足够点击和花费，但没有订单

示例：

```yaml
clicks: 25
spend: 30
orders: 0
```

Amazon 官方资料中常见的参考原则是，在将 Keyword 作为 Negative Target 前，应先积累足够点击数据。部分官方指南使用至少 20 次点击作为评估参考。

但这不等于：

```text
点击达到 20 次且 0 订单，就必须否定。
```

还需要考虑：

- Product Price
- Average CPC
- Expected CVR
- Target ACoS
- Break-even ACoS
- Search Term Relevance
- Campaign Objective
- Product Launch Stage
- Attribution Delay

项目建议：

```text
点击量达到最低样本要求
AND 花费达到可接受测试成本
AND 订单为 0 或明显低于预期
AND Search Term 不是战略性核心词
→ 标记为 Negative Candidate
```

如果 Search Term 高度相关，应优先考虑：

- Lower Bid
- Move to Manual Exact
- Continue Observing
- Check Listing Conversion
- Separate into another Campaign

## 4. 情况三：有销售，但 ACoS 长期明显高于目标

示例：

```yaml
spend: 60
sales: 80
acos: 0.75
target_acos: 0.30
```

推荐动作顺序：

```text
降低 Bid
→ 单独隔离
→ 限制 Match Type
→ 检查 Listing 和价格
→ 继续观察
→ 最后才考虑否定
```

有销售但高 ACoS 时，否定通常不应是第一步。

## 5. 情况四：不符合 Campaign 战略结构

Search Term 可能产生订单，但不符合当前 Campaign 的目标。

示例：

- Brand Defense Campaign 不希望大量匹配 Generic Terms
- New Customer Campaign 不希望预算消耗在自有品牌词
- Exact Campaign 已单独控制某个搜索词，Broad Campaign 不应继续抢流量
- Product Launch Campaign 与 Profitability Campaign 需要不同流量结构

这类否定用于：

- Campaign Traffic Isolation
- Budget Ownership
- Bid Control
- Search Term Routing
- Campaign Structure Management

## 6. Negative Exact 和 Negative Phrase

### Negative Exact

适合：

- 只排除一个具体 Search Term
- 不希望影响其他相关长尾词
- 搜索词本身表现差，但其中部分词仍有价值
- 系统自动生成的第一阶段建议

### Negative Phrase

适合：

- 某个短语代表明显无关的购买意图
- 包含该短语的大量查询均无价值
- 已确认不会误伤相关流量

风险更高，必须人工确认。

## 7. 不应直接否定的情况

- Clicks 很少
- 统计周期太短
- 报表结束日期距离当前时间太近
- Search Term 高度相关
- Product 正处于 Launch Stage
- 缺少 Target ACoS
- 缺少 Break-even ACoS
- Listing 最近发生重大变化
- Campaign 目标是 Ranking 或 Awareness
- 有销售，只是短期 ACoS 较高

## 8. 推荐输出格式

```yaml
search_term: "example search term"
recommendation: negative_candidate
suggested_negative_match_type: exact
confidence: medium
evidence:
  clicks: 24
  spend: 28.50
  orders: 0
  sales: 0
relevance_assessment: low
reason: "Enough clicks and spend were accumulated without attributed orders."
risks:
  - "The attribution window may not be complete."
  - "The product margin and target ACoS were not provided."
human_review_required: true
```

## 9. 项目规则

[OFFICIAL PRINCIPLE]

Amazon 支持使用 Negative Targeting 排除不符合目标的 Search Term、Keyword、ASIN 或 Product Target。

[PROJECT RULE]

任何否定建议必须同时考虑相关性、点击数、花费、订单、目标 ACoS 和数据成熟度。

[GUARDRAIL]

第一版系统不得自动调用 Amazon Ads API 添加 Negative Keyword。所有建议只用于人工审核和导出。

## 10. Official sources

- Amazon Ads, Targeting with Sponsored Products:
  https://advertising.amazon.com/en-us/library/guides/targeting-with-sponsored-products/
- Amazon Ads, Search term report for Sponsored Products:
  https://advertising.amazon.com/help/G3HEFZYWZF84NPS9

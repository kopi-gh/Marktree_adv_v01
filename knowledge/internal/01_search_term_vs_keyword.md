---
title: Search Term vs Keyword
source_type: mixed
official_source_names:
  - Amazon Ads - Targeting with Sponsored Products
  - Amazon Ads - Search term report for Sponsored Products
last_reviewed: 2026-07-27
applies_to:
  - sponsored_products
topic:
  - search_terms
  - keywords
  - reporting
internal_interpretation: true
---

# Search Term 和 Keyword 的区别

## 1. 核心定义

### Search Term

Search Term，也可称为 Customer Search Term 或 Customer Shopping Query，是顾客实际在 Amazon 中输入、或由 Amazon 系统判定与广告匹配的查询或商品上下文。

示例：

```text
mouse trap bucket lid
```

如果顾客实际搜索了这句话，它就是 Search Term。

在部分非普通搜索场景中，Search Term Report 中也可能出现 ASIN 或商品匹配对象，因此 Search Term 不应被程序简单假设为“顾客输入的一段普通文本”。

### Keyword

Keyword 是广告主在 Manual Keyword Targeting 中主动设置并竞价的投放词。

示例：

```text
bucket mouse trap
```

广告主可以为 Keyword 设置：

- Broad Match
- Phrase Match
- Exact Match
- Bid
- Status

Keyword 是投放条件，Search Term 是实际触发广告的顾客查询或匹配对象。

## 2. 两者之间的关系

```text
Keyword = 广告主设置的投放条件
Search Term = 顾客实际产生的搜索或匹配行为
```

一个 Keyword 可以匹配多个 Search Term。

示例：

```text
Keyword:
bucket mouse trap

Match Type:
Broad

Possible Search Terms:
mouse bucket trap
bucket lid mouse trap
best trap for mice using bucket
reusable rat bucket trap
```

因此，不能直接把 Keyword 和 Search Term 当成同一个字段，也不能只看 Keyword 层级的数据来判断每一个实际搜索词的质量。

## 3. Match Type 的影响

### Broad Match

覆盖范围最大，可能匹配词序变化、相关词、同义词、更长的搜索表达和相关购物意图。

优点是便于探索流量，缺点是容易带来低相关 Search Term。

### Phrase Match

通常要求顾客查询中包含该短语或接近变体，但可以在短语前后增加其他词。

控制力高于 Broad，探索能力高于 Exact。

### Exact Match

匹配范围最窄，主要匹配该关键词及其 Close Variations。

即使是 Exact，也不应假设只有字符完全一致的 Search Term。

## 4. Automatic Campaign 中可能没有 Keyword

Automatic Targeting Campaign 不要求广告主主动设置 Keyword。

Amazon 会根据商品标题、商品详情、类目、历史购物查询、相似商品和互补商品，自动决定广告可能匹配哪些 Search Term 或商品页面。

自动广告中的数据关系通常更接近：

```text
Automatic Targeting Group
        ↓
Customer Search Term / ASIN / Product Context
```

而不是：

```text
Keyword
        ↓
Search Term
```

## 5. Search Term Report 和 Targeting Report 的区别

### Search Term Report

回答的问题：

```text
顾客实际通过什么查询或匹配对象触发了广告？
```

适合用于：

- 发现高价值 Search Term
- 发现无效 Search Term
- 发现潜在 Negative Keyword
- 发现可迁移到 Manual Exact 的搜索词
- 查看实际顾客意图

Search Term Report 通常只包含至少获得过一次广告点击的 Search Term，因此不能完整反映所有有曝光但没有点击的查询。

### Targeting Report

回答的问题：

```text
广告主或 Amazon 系统投放了什么 Target？
```

Target 可能是 Keyword、Automatic Targeting Group、ASIN、Category 或其他 Targeting Expression。

适合用于：

- 调整 Keyword 或 Product Target Bid
- 查看 Match Type 层级表现
- 比较不同 Target 的 ACoS、ROAS、CTR 和 CVR
- 决定暂停或保留某个 Target

## 6. 项目数据模型建议

不要把以下字段全部映射为一个 `keyword`：

```text
Customer Search Term
Keyword
Targeting
ASIN
Automatic Targeting Group
```

建议分开：

```yaml
report_type: search_term
customer_search_term: "bucket lid mouse trap"
keyword: "bucket mouse trap"
match_type: "broad"
targeting_expression: "bucket mouse trap"
targeting_type: "keyword"
automatic_targeting_group: null
matched_product_asin: null
```

自动广告示例：

```yaml
report_type: search_term
customer_search_term: "B08XXXXXXX"
keyword: null
match_type: null
targeting_expression: "substitutes"
targeting_type: "automatic"
automatic_targeting_group: "substitutes"
matched_product_asin: "B08XXXXXXX"
```

## 7. 项目规则

[OFFICIAL PRINCIPLE]

Search Term 和 Keyword 是不同层级的概念。Keyword 是广告主设置的 Target，Search Term 是实际匹配到的顾客查询或商品上下文。

[PROJECT RULE]

系统必须分别保存 Search Term、Keyword 和 Targeting，不得统一写入一个字段。

[GUARDRAIL]

系统不得因为某个 Search Term 表现差，就自动认定其上层 Keyword 整体无效。应先判断问题是具体 Search Term、Match Type、Keyword、Product Target，还是 Listing 转化问题。

## 8. Official sources

- Amazon Ads, Targeting with Sponsored Products:
  https://advertising.amazon.com/en-us/library/guides/targeting-with-sponsored-products/
- Amazon Ads, Search term report for Sponsored Products:
  https://advertising.amazon.com/help/G3HEFZYWZF84NPS9

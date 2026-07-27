---
title: Automatic, Manual Keyword and Product Targeting
source_type: mixed
official_source_names:
  - Amazon Ads - Targeting with Sponsored Products
  - Amazon Ads - Sponsored Products Best Practices
last_reviewed: 2026-07-27
applies_to:
  - sponsored_products
topic:
  - targeting
  - automatic_targeting
  - manual_targeting
  - product_targeting
internal_interpretation: true
---

# Automatic、Manual Keyword 和 Product Targeting 的区别

## 1. 正确的分类关系

```text
Sponsored Products Targeting
├─ Automatic Targeting
└─ Manual Targeting
   ├─ Keyword Targeting
   └─ Product Targeting
```

Product Targeting 通常是 Manual Targeting 下的一种方式。

## 2. Automatic Targeting

广告主选择：

- Advertised Product
- Daily Budget
- Default Bid
- Optional Targeting Group Bid

Amazon 根据商品信息和购物行为决定广告可能匹配哪些查询或商品。

常见 Automatic Targeting Groups：

### Close Match

匹配与商品高度相关的查询。

### Loose Match

匹配与商品较宽泛相关的查询。

### Substitutes

展示在相似或可替代商品的相关环境中。

### Complements

展示在与被推广商品互补的商品环境中。

### 优点

- 建立速度快
- 不需要先准备大量 Keyword
- 适合新品探索
- 能发现新 Search Term
- 能发现新 ASIN 或 Product Target
- 可作为 Manual Campaign 的数据来源

### 缺点

- 控制力较弱
- 容易产生低相关流量
- 需要持续查看 Search Term Report
- 不同自动匹配组表现可能差异很大

## 3. Manual Keyword Targeting

广告主主动选择 Keyword，并设置：

- Broad Match
- Phrase Match
- Exact Match
- Bid
- Status

示例：

```yaml
keyword: "bucket mouse trap"
match_type: "phrase"
bid: 0.80
```

### 优点

- 控制力更强
- 可以单独调整 Keyword Bid
- 可以区分 Broad、Phrase 和 Exact
- 可以把优质 Search Term 单独 Harvest
- 便于进行精细化预算和结构管理

### 缺点

- 需要 Keyword Research
- 可能遗漏新搜索词
- Broad 和 Phrase 仍会匹配多个 Search Term
- 需要持续维护 Keyword 和 Negative Target

## 4. Manual Product Targeting

广告主可以选择：

- Specific ASIN
- Product Category
- Brand
- Similar Products
- Complementary Products
- Available category refinements

示例：

```yaml
target_type: "product"
target_asin: "B08XXXXXXX"
bid: 0.75
```

Category Targeting 示例：

```yaml
target_type: "category"
category: "Pest Control Traps"
bid: 0.60
```

### 优点

- 可以直接投放竞品 ASIN
- 可以防守自己的商品详情页
- 可以覆盖互补商品
- 可以按 Category 扩展流量
- 可以覆盖 Keyword Campaign 无法直接控制的商品页面场景

### 缺点

- Category 可能过宽
- ASIN 流量质量差异很大
- Product Detail Page 流量意图可能与搜索流量不同
- 需要结合 Targeting Report 和 Search Term Report 分析

## 5. 三种方式如何配合

```text
Automatic Campaign
→ 发现 Search Term 和 ASIN

Manual Keyword Campaign
→ 精细控制高价值 Search Term 对应的 Keyword

Manual Product Targeting Campaign
→ 定向竞品、互补品、类别和自有 ASIN

Negative Targeting
→ 控制重叠、无效流量和 Campaign 分流
```

## 6. 推荐的流量迁移逻辑

### Automatic → Manual Exact

Automatic Campaign 发现高表现 Search Term 后，可以建立 Manual Exact Keyword，以便单独设置 Bid 和 Budget。

### Automatic → Product Targeting

如果发现某个 ASIN 持续产生转化，可以加入 Manual Product Targeting Campaign。

### 避免流量冲突

当高价值 Search Term 已迁移到 Manual Exact Campaign 后，可根据策略考虑在 Automatic 或 Broad Campaign 中添加 Negative Exact。

## 7. 项目数据模型建议

Automatic：

```yaml
targeting_mode: automatic
automatic_targeting_group: close_match
keyword: null
match_type: null
product_target_asin: null
category_target: null
```

Manual Keyword：

```yaml
targeting_mode: manual_keyword
keyword: "bucket mouse trap"
match_type: "broad"
automatic_targeting_group: null
product_target_asin: null
category_target: null
```

Manual Product：

```yaml
targeting_mode: manual_product
keyword: null
match_type: null
automatic_targeting_group: null
product_target_asin: "B08XXXXXXX"
category_target: null
```

## 8. 项目规则

[OFFICIAL PRINCIPLE]

Automatic Targeting 由 Amazon 根据商品和购物行为匹配流量。Manual Targeting 由广告主主动选择 Keyword 或 Product Target。

[PROJECT RULE]

系统必须先识别 Targeting Mode，再解释指标和建议。不能使用同一套规则无差别处理 Automatic、Manual Keyword 和 Product Targeting。

[GUARDRAIL]

系统不得把 ASIN Product Target 当成普通 Keyword，也不得把 Automatic Targeting Group 当成 Customer Search Term。

## 9. Official sources

- Amazon Ads, Targeting with Sponsored Products:
  https://advertising.amazon.com/en-us/library/guides/targeting-with-sponsored-products/
- Amazon Ads, Sponsored Products Best Practices:
  https://advertising.amazon.com/en-us/library/guides/sponsored-products-best-practices/

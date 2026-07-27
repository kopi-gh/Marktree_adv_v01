---
title: High ACoS Diagnosis and Recommended Actions
source_type: mixed
official_source_names:
  - Amazon Ads - ACoS guide
  - Amazon Ads - Measure and Improve Campaigns
  - Amazon Ads - Dynamic Bidding
  - Amazon Ads - Sponsored Products Best Practices
last_reviewed: 2026-07-27
applies_to:
  - sponsored_products
topic:
  - acos
  - bidding
  - optimization
automation_level: recommendation_only
internal_interpretation: true
---

# 高 ACoS 可能采取哪些动作

## 1. ACoS 的定义

```text
ACoS = Ad Spend ÷ Ad-attributed Sales
```

示例：

```text
Ad Spend = $30
Ad-attributed Sales = $100
ACoS = 30%
```

不存在适用于所有卖家和 Campaign 的统一“好 ACoS”。

需要结合：

- Product Margin
- Break-even ACoS
- Target ACoS
- Campaign Objective
- Product Lifecycle
- Ranking Strategy
- Growth Strategy
- Inventory Situation

## 2. Break-even ACoS 和 Target ACoS

```yaml
break_even_acos: 0.42
target_acos: 0.30
campaign_objective: profitability
```

如果缺少这些参数，系统只能判断 ACoS 相对高低，不能准确判断是否盈利。

## 3. 高 ACoS 的主要原因

```text
ACoS ≈ CPC ÷ (CVR × Average Order Value)
```

常见原因：

- CPC 过高
- CVR 过低
- Average Order Value 太低
- Search Term 相关性差
- Match Type 过宽
- Product Target 质量差
- Placement Bid 太激进
- Listing 转化能力差
- Price、Coupon、Review 或 Delivery 发生变化

## 4. 动作一：降低 Bid

适用情况：

- Target 有销售
- ACoS 高于目标
- CPC 偏高
- 流量仍然相关
- 不希望立即暂停

项目建议：

```text
首次降低 10%–20%
观察完整归因周期
再决定是否继续调整
```

该百分比属于内部 SOP，不是 Amazon 官方固定标准。

## 5. 动作二：添加 Negative Search Term

适用情况：

- Broad、Phrase 或 Automatic Target 整体仍有价值
- 只有部分 Search Term 持续浪费预算
- Search Term 明显不相关
- Search Term 有足够点击和花费但没有订单

精确排除无效 Search Term，通常比直接暂停整个 Keyword 更合理。

## 6. 动作三：暂停长期低表现 Target

适用情况：

- 数据足够
- Target 长期无法达到目标
- 降 Bid 后仍不改善
- 不属于战略性 Target
- 没有明显 Listing 或价格异常

系统第一版只输出：

```yaml
recommendation: pause_candidate
human_review_required: true
```

## 7. 动作四：拆分 Match Type 或 Campaign

如果某个 Search Term 在 Broad 或 Automatic Campaign 中表现较好，可以：

- Harvest to Manual Exact
- 建立独立 Campaign
- 设置独立 Bid
- 设置独立 Budget
- 添加 Negative Exact 做流量分流

## 8. 动作五：检查 Listing 转化问题

如果：

```text
CTR 正常或较高
Clicks 较多
CVR 较低
ACoS 较高
```

需要检查：

- Main Image
- Title
- Bullet Points
- Price
- Coupon
- Reviews
- Rating
- Delivery Time
- Featured Offer
- Product Relevance
- Product Detail Completeness

系统不应断言高 ACoS 完全由 Keyword 导致。

## 9. 动作六：重新分配 Budget

增加 Budget 主要解决：

```text
高表现 Campaign 因预算不足错失流量
```

不能修复：

```text
Campaign 转化差或流量不相关
```

## 10. 动作七：调整 Bidding Strategy

常见策略：

- Fixed Bids
- Dynamic Bids — Down Only
- Dynamic Bids — Up and Down

Dynamic Down Only 更适合成本控制和测试阶段。

Dynamic Up and Down 更适合已有稳定转化、愿意承担更高 CPC 的扩量场景。

不能因为 ACoS 高就机械切换策略。

## 11. 动作八：检查 Placement

高 ACoS 可能集中在：

- Top of Search
- Rest of Search
- Product Pages

应检查 Placement Report、Placement Bid Adjustment、Dynamic Bidding Strategy 和 Target Bid。

## 12. 推荐诊断顺序

```text
1. 获取 Target ACoS 和 Break-even ACoS
2. 判断数据是否成熟
3. 判断问题来自 CPC、CVR 还是相关性
4. 找出具体低效 Search Term 或 Target
5. 优先小幅降 Bid
6. 排除明显无关 Search Term
7. 检查 Listing 转化
8. 检查 Match Type 和 Campaign 结构
9. 检查 Placement
10. 观察完整归因周期
11. 最后才考虑暂停
```

## 13. 推荐输出格式

```yaml
target: "bucket mouse trap"
target_type: keyword
current_acos: 0.62
target_acos: 0.30
recommendation: lower_bid
suggested_change: "-15%"
confidence: medium
reason:
  - "The target generated sales but ACoS is materially above target."
  - "The traffic remains relevant, so pausing is not the first action."
risks:
  - "The report does not include product margin."
  - "The attribution window may not be complete."
human_review_required: true
```

## 14. 项目规则

[OFFICIAL PRINCIPLE]

ACoS 应结合业务目标、利润率和 Break-even ACoS 判断，不存在适用于所有广告主的统一理想值。

[PROJECT RULE]

系统必须先诊断 CPC、CVR、相关性、Listing 和 Placement，再推荐动作。

[GUARDRAIL]

第一版不得根据固定 ACoS 阈值自动修改 Bid、Budget 或 Target 状态。

## 15. Official sources

- Amazon Ads, ACoS guide:
  https://advertising.amazon.com/zh-cn/library/guides/acos-advertising-cost-of-sales
- Amazon Ads, Measure and Improve Campaigns:
  https://advertising.amazon.com/library/guides/measure-improve-campaigns
- Amazon Ads, Dynamic Bidding:
  https://advertising.amazon.com/library/guides/dynamic-bidding-sponsored-products
- Amazon Ads, Sponsored Products Best Practices:
  https://advertising.amazon.com/en-us/library/guides/sponsored-products-best-practices/

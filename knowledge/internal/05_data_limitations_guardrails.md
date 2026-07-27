---
title: Data Limitations and Execution Guardrails
source_type: mixed
official_source_names:
  - Amazon Ads - Search term report for Sponsored Products
  - Amazon Ads - Attribution
  - Amazon Ads - ACoS guide
  - Amazon Ads - Measure and Improve Campaigns
last_reviewed: 2026-07-27
applies_to:
  - sponsored_products
topic:
  - data_quality
  - attribution
  - risk
  - automation_guardrails
automation_level: recommendation_only
internal_interpretation: true
---

# 当前数据有哪些限制，为什么不能直接执行建议

## 1. Search Term Report 只包含产生过点击的 Search Term

因此不能完整覆盖：

- 有曝光但没有点击的查询
- 所有低 CTR 查询
- 所有广告展示机会
- Campaign Manager 中的全部曝光数据

只使用 Search Term Report，无法完整诊断所有曝光和 CTR 问题。

## 2. 销售是广告归因销售，不是即时销售

点击后，订单可能在数天后才出现并被归因。

如果报表结束日期距离当前时间很近，最后几天的数据可能尚未完全成熟。

```text
昨天产生 20 次点击和 0 订单
```

不能立即得出该 Search Term 一定无效。

## 3. Ad-attributed Sales 不等于 Incremental Sales

广告归因只能说明顾客点击广告后，在归因窗口内完成购买。

不能证明没有广告时顾客一定不会购买。

顾客可能同时受到：

- Organic Ranking
- Brand Awareness
- Previous Product Visits
- Other Ads
- Promotions
- Reviews
- External Traffic
- Repeat Purchase Behavior

因此，应使用 `ad-attributed sales`，而不是“广告创造的全部新增销售”。

## 4. 报表没有完整利润数据

通常不包含：

- Product Cost
- FBA Fee
- Referral Fee
- Storage Cost
- Return Cost
- Coupon Cost
- Shipping Cost
- Tax
- Promotion Discount
- Actual Margin

没有这些数据，系统不能准确判断该 Search Term 是否真正盈利。

## 5. 不知道 Campaign 真实目标

```text
Profitability Campaign:
ACoS 50% 可能不可接受

Product Launch Campaign:
ACoS 50% 可能暂时可接受

Brand Defense Campaign:
可能更关注流量保护

Ranking Campaign:
可能接受短期亏损
```

系统至少需要：

```yaml
campaign_objective: profitability
target_acos: 0.30
break_even_acos: 0.42
```

## 6. 缺少 Listing 状态和外部变化

单份广告报表通常无法说明：

- Product 是否缺货
- Featured Offer 是否丢失
- Price 是否变化
- Coupon 是否变化
- Reviews 或 Rating 是否下降
- Main Image 或 Title 是否修改
- Competitor 是否降价
- Delivery Time 是否变长
- Seasonality 是否变化
- Product 是否受到限制

因此，系统只能给出可能原因和进一步检查方向。

## 7. 一份报表不能覆盖所有广告层级

不同问题需要不同报表：

- Search Term Report
- Targeting Report
- Advertised Product Report
- Placement Report
- Purchased Product Report
- Performance Over Time Report

只上传 Search Term Report 时，不能完整回答：

- 哪个 Placement 导致高 ACoS
- 哪个 Advertised ASIN 转化差
- 顾客最终购买了哪个 ASIN
- Campaign 是否正在改善或恶化
- 是否存在时间趋势

## 8. 聚合数据可能掩盖时间变化

```yaml
acos: 0.35
```

可能掩盖：

```text
前 15 天 ACoS：20%
后 15 天 ACoS：60%
```

系统应尽量获取：

```yaml
report_start_date: 2026-07-01
report_end_date: 2026-07-30
time_granularity: daily
```

## 9. 小样本容易产生极端指标

示例：

```yaml
clicks: 1
orders: 1
acos: 0.05
```

表现看起来很好，但样本非常小。

系统必须区分 Performance 和 Data Confidence。

```yaml
recommendation: increase_bid
confidence: low
reason: "Only one attributed order is available."
```

## 10. 指标之间存在上下文依赖

### 高 CTR、低 CVR

可能说明广告吸引人，但 Listing、价格或产品相关性不足。

### 低 CTR、高 CVR

可能说明流量少但精准，或者 Main Image 和 Title 吸引力不足。

### 高 ACoS、有销售

可能需要降 Bid，而不是否定。

### 低 ACoS、数据很少

不应立即大幅提高 Bid。

## 11. 为什么不能自动执行建议

自动执行错误可能导致：

- 有价值 Search Term 被阻断
- Broad 或 Phrase 流量被误伤
- 新品测试过早终止
- Sales 和 Organic Ranking 下降
- 高价值 Placement 丢失
- Campaign 结构被破坏
- Budget 被错误转移

第一版必须遵循：

```text
Analyze
→ Recommend
→ Explain
→ Show Evidence
→ Human Review
→ Manual Execution
```

## 12. 第一版执行模式

```yaml
execution_mode: recommendation_only
```

允许：

- 生成 Negative Candidate
- 生成 Bid Adjustment Suggestion
- 显示证据和来源
- 显示 Confidence
- 导出 CSV 或 JSON
- 提供人工审核清单

不允许：

- 自动调用 Amazon Ads API
- 自动添加 Negative Keyword
- 自动暂停 Campaign
- 自动修改 Budget
- 自动删除 Target
- 自动大幅调整 Bid

## 13. 后续人工审批流程

```text
Agent 生成建议
→ 用户逐条勾选
→ 显示修改前后差异
→ 风险提示
→ 二次确认
→ 执行 API 调用
```

高风险操作必须额外确认：

- Negative Phrase
- Pause Campaign
- Delete Keyword
- Large Bid Reduction
- Large Budget Change
- Batch Modification
- Cross-campaign Changes

## 14. 推荐输出字段

```yaml
recommendation_id: "rec_001"
action: negative_candidate
target: "example search term"
confidence: medium
data_quality: partial
evidence:
  clicks: 24
  spend: 28.50
  orders: 0
assumptions:
  - "Target ACoS was not provided."
limitations:
  - "The attribution window may not be complete."
  - "Product margin is unavailable."
risks:
  - "A negative phrase could block related long-tail searches."
human_review_required: true
execution_allowed: false
```

## 15. 项目规则

[OFFICIAL PRINCIPLE]

Amazon Ads 的不同报表和归因数据只能回答特定层级的问题。ACoS、Orders 和 Sales 必须结合利润、目标和归因窗口解释。

[PROJECT RULE]

所有建议必须带 Evidence、Confidence、Assumptions、Limitations 和 Risks。

[GUARDRAIL]

第一版只允许 Recommendation Mode，不允许任何自动广告修改。

## 16. Official sources

- Amazon Ads, Search term report for Sponsored Products:
  https://advertising.amazon.com/help/G3HEFZYWZF84NPS9
- Amazon Ads, Attribution:
  https://advertising.amazon.com/help/GMH8A8AJSH4ATV6T
- Amazon Ads, ACoS guide:
  https://advertising.amazon.com/zh-cn/library/guides/acos-advertising-cost-of-sales
- Amazon Ads, Measure and Improve Campaigns:
  https://advertising.amazon.com/library/guides/measure-improve-campaigns

from __future__ import annotations

import io
from typing import Any

import pandas as pd


COLUMN_ALIASES = {
    "campaign": ["广告活动", "Campaign", "Campaign Name", "Campaign name"],
    "ad_group": ["广告组", "Ad Group", "Ad Group Name", "Ad group name"],
    "keyword": [
        "关键词",
        "搜索词",
        "客户搜索词",
        "Customer Search Term",
        "Search Term",
        "Keyword",
        "Targeting",
    ],
    "match_type": ["匹配方式", "Match Type", "Match type"],
    "status": ["有效状态", "服务状态", "Status", "State"],
    "bid": ["竞价", "Bid"],
    "spend": ["花费", "Spend", "Cost"],
    "sales": ["广告销售额", "Sales", "7 Day Total Sales", "7天总销售额"],
    "orders": ["广告订单", "Orders", "7 Day Total Orders", "7天总订单数"],
    "units": ["广告销量", "Units", "7 Day Total Units", "7天总销量"],
    "impressions": ["曝光量", "Impressions"],
    "clicks": ["点击", "Clicks"],
    "ctr": ["CTR", "点击率"],
    "cvr": ["CVR", "转化率", "Conversion Rate"],
    "cpc": ["CPC", "每次点击成本", "Cost Per Click"],
    "acos": ["ACoS", "ACOS", "广告投入产出比"],
    "roas": ["ROAS"],
}


def read_report_file(filename: str, content: bytes) -> pd.DataFrame:
    """
    Read CSV/XLSX ad report. It tries to detect the correct header row.
    """
    lower_name = filename.lower()

    if lower_name.endswith((".xlsx", ".xls")):
        return _read_excel_with_header_detection(content)

    if lower_name.endswith(".csv"):
        return _read_csv_with_header_detection(content)

    raise ValueError("Unsupported file type. Please upload .csv, .xlsx, or .xls file.")


def _read_excel_with_header_detection(content: bytes) -> pd.DataFrame:
    best_df = None
    best_score = -1

    for header_row in range(0, 6):
        try:
            df = pd.read_excel(io.BytesIO(content), header=header_row)
            score = _column_match_score(df)
            if score > best_score:
                best_df = df
                best_score = score
        except Exception:
            continue

    if best_df is None or best_score <= 0:
        raise ValueError("Could not detect valid Excel header row.")

    return _clean_raw_dataframe(best_df)


def _read_csv_with_header_detection(content: bytes) -> pd.DataFrame:
    encodings = ["utf-8-sig", "utf-8", "gbk", "gb18030"]
    best_df = None
    best_score = -1

    for encoding in encodings:
        for header_row in range(0, 6):
            try:
                df = pd.read_csv(io.BytesIO(content), header=header_row, encoding=encoding)
                score = _column_match_score(df)
                if score > best_score:
                    best_df = df
                    best_score = score
            except Exception:
                continue

    if best_df is None or best_score <= 0:
        raise ValueError("Could not detect valid CSV header row.")

    return _clean_raw_dataframe(best_df)


def _clean_raw_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df.dropna(axis=0, how="all")
    df = df.dropna(axis=1, how="all")
    df.columns = [str(c).strip() for c in df.columns]
    return df


def _column_match_score(df: pd.DataFrame) -> int:
    columns = {str(c).strip().lower() for c in df.columns}
    score = 0

    for aliases in COLUMN_ALIASES.values():
        for alias in aliases:
            if alias.lower() in columns:
                score += 1
                break

    return score


def find_column(df: pd.DataFrame, canonical_name: str) -> str | None:
    aliases = COLUMN_ALIASES.get(canonical_name, [])
    lower_to_original = {str(c).strip().lower(): c for c in df.columns}

    for alias in aliases:
        key = alias.lower()
        if key in lower_to_original:
            return lower_to_original[key]

    return None


def to_number(value: Any) -> float:
    if pd.isna(value):
        return 0.0

    text = str(value).strip()
    if text == "":
        return 0.0

    text = (
        text.replace("$", "")
        .replace("￥", "")
        .replace("¥", "")
        .replace(",", "")
        .replace(" ", "")
    )

    is_percent = text.endswith("%")
    if is_percent:
        text = text[:-1]

    try:
        number = float(text)
    except ValueError:
        return 0.0

    if is_percent:
        return number / 100

    return number


def normalize_report(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert mixed Amazon report columns into normalized English columns.
    """
    col_map = {name: find_column(df, name) for name in COLUMN_ALIASES.keys()}

    normalized = pd.DataFrame()

    normalized["campaign"] = _get_text_series(df, col_map["campaign"])
    normalized["ad_group"] = _get_text_series(df, col_map["ad_group"])
    normalized["keyword"] = _get_text_series(df, col_map["keyword"])
    normalized["match_type"] = _get_text_series(df, col_map["match_type"])
    normalized["status"] = _get_text_series(df, col_map["status"])

    for metric in [
        "bid",
        "spend",
        "sales",
        "orders",
        "units",
        "impressions",
        "clicks",
        "ctr",
        "cvr",
        "cpc",
        "acos",
        "roas",
    ]:
        normalized[metric] = _get_number_series(df, col_map[metric])

    normalized = normalized.dropna(axis=0, how="all")

    # Remove summary rows.
    normalized = normalized[
        ~normalized["keyword"].str.contains("总计|汇总|合计|total|summary", case=False, na=False)
    ]

    # Remove rows without useful keyword/search term.
    normalized = normalized[normalized["keyword"].str.strip() != ""]

    # Recalculate important metrics using raw numbers.
    normalized["ctr_calc"] = _safe_div(normalized["clicks"], normalized["impressions"])
    normalized["cvr_calc"] = _safe_div(normalized["orders"], normalized["clicks"])
    normalized["cpc_calc"] = _safe_div(normalized["spend"], normalized["clicks"])
    normalized["acos_calc"] = _safe_div(normalized["spend"], normalized["sales"])
    normalized["roas_calc"] = _safe_div(normalized["sales"], normalized["spend"])

    # Prefer recalculated values.
    normalized["ctr"] = normalized["ctr_calc"]
    normalized["cvr"] = normalized["cvr_calc"]
    normalized["cpc"] = normalized["cpc_calc"]
    normalized["acos"] = normalized["acos_calc"]
    normalized["roas"] = normalized["roas_calc"]

    normalized = normalized.drop(columns=["ctr_calc", "cvr_calc", "cpc_calc", "acos_calc", "roas_calc"])

    return normalized.reset_index(drop=True)


def _get_text_series(df: pd.DataFrame, col: str | None) -> pd.Series:
    if col is None:
        return pd.Series([""] * len(df), index=df.index)
    return df[col].fillna("").astype(str).str.strip()


def _get_number_series(df: pd.DataFrame, col: str | None) -> pd.Series:
    if col is None:
        return pd.Series([0.0] * len(df), index=df.index)
    return df[col].apply(to_number).astype(float)


def _safe_div(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    result = numerator / denominator.replace(0, pd.NA)
    return result.fillna(0.0).astype(float)


def classify_keywords(df: pd.DataFrame) -> pd.DataFrame:
    """
    Simple rule-based keyword classification.
    Thresholds can be tuned later in the UI.
    """
    result = df.copy()

    categories = []
    actions = []

    for _, row in result.iterrows():
        spend = row["spend"]
        sales = row["sales"]
        clicks = row["clicks"]
        impressions = row["impressions"]
        orders = row["orders"]
        acos = row["acos"]
        roas = row["roas"]
        ctr = row["ctr"]
        cvr = row["cvr"]

        if spend >= 10 and sales == 0:
            category = "Waste: spend without sales"
            action = "Review as negative keyword candidate or reduce bid."
        elif spend >= 10 and acos >= 0.60:
            category = "High ACoS"
            action = "Reduce bid, isolate term, or check conversion problem."
        elif sales > 0 and acos > 0 and acos <= 0.25:
            category = "Winner"
            action = "Consider increasing budget or separating into exact match campaign."
        elif clicks >= 8 and orders == 0:
            category = "Low conversion"
            action = "Check listing, price, product relevance, or reduce bid."
        elif impressions >= 1000 and ctr < 0.002:
            category = "Low CTR"
            action = "Check main image, title, price, or keyword relevance."
        elif sales > 0 and spend < 5 and roas >= 3:
            category = "Scaling opportunity"
            action = "Increase bid gradually and monitor ACoS."
        elif clicks < 3 and impressions < 300:
            category = "Insufficient data"
            action = "Keep observing until enough clicks/impressions."
        else:
            category = "Observe"
            action = "Monitor performance before making strong changes."

        categories.append(category)
        actions.append(action)

    result["category"] = categories
    result["rule_based_action"] = actions

    return result


def build_summary(df: pd.DataFrame) -> dict[str, Any]:
    total_spend = float(df["spend"].sum())
    total_sales = float(df["sales"].sum())
    total_orders = float(df["orders"].sum())
    total_units = float(df["units"].sum())
    total_clicks = float(df["clicks"].sum())
    total_impressions = float(df["impressions"].sum())

    summary = {
        "total_spend": round(total_spend, 2),
        "total_sales": round(total_sales, 2),
        "total_orders": int(total_orders),
        "total_units": int(total_units),
        "total_clicks": int(total_clicks),
        "total_impressions": int(total_impressions),
        "overall_acos": round(total_spend / total_sales, 4) if total_sales > 0 else None,
        "overall_roas": round(total_sales / total_spend, 4) if total_spend > 0 else None,
        "overall_ctr": round(total_clicks / total_impressions, 4) if total_impressions > 0 else None,
        "overall_cvr": round(total_orders / total_clicks, 4) if total_clicks > 0 else None,
        "average_cpc": round(total_spend / total_clicks, 4) if total_clicks > 0 else None,
        "keyword_count": int(len(df)),
    }

    return summary


def top_records(df: pd.DataFrame, category: str, sort_by: str, n: int = 10) -> list[dict[str, Any]]:
    selected = df[df["category"] == category].copy()

    if selected.empty:
        return []

    selected = selected.sort_values(sort_by, ascending=False).head(n)

    cols = [
        "keyword",
        "campaign",
        "ad_group",
        "match_type",
        "spend",
        "sales",
        "orders",
        "clicks",
        "impressions",
        "acos",
        "roas",
        "ctr",
        "cvr",
        "category",
        "rule_based_action",
    ]

    records = selected[cols].to_dict(orient="records")
    return _round_records(records)


def _round_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rounded = []

    for record in records:
        new_record = {}
        for key, value in record.items():
            if isinstance(value, float):
                new_record[key] = round(value, 4)
            else:
                new_record[key] = value
        rounded.append(new_record)

    return rounded


def analyze_ad_report(filename: str, content: bytes) -> dict[str, Any]:
    raw_df = read_report_file(filename, content)
    normalized_df = normalize_report(raw_df)
    classified_df = classify_keywords(normalized_df)
    summary = build_summary(classified_df)

    category_counts = (
        classified_df["category"]
        .value_counts()
        .reset_index()
        .rename(columns={"category": "count", "index": "category"})
        .to_dict(orient="records")
    )

    analysis = {
        "summary": summary,
        "category_counts": category_counts,
        "top_winners": top_records(classified_df, "Winner", "sales"),
        "waste_terms": top_records(classified_df, "Waste: spend without sales", "spend"),
        "high_acos_terms": top_records(classified_df, "High ACoS", "spend"),
        "low_conversion_terms": top_records(classified_df, "Low conversion", "clicks"),
        "low_ctr_terms": top_records(classified_df, "Low CTR", "impressions"),
        "scaling_opportunities": top_records(classified_df, "Scaling opportunity", "sales"),
        "preview_rows": _round_records(classified_df.head(30).to_dict(orient="records")),
        "all_rows": _round_records(classified_df.to_dict(orient="records")),
    }

    return analysis
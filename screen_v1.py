#!/usr/bin/env python3
"""Transparent first-pass A-share screening from a user-supplied CSV.

No network access and no fabricated market data. See README_A股筛选V1.md for
input fields, thresholds, and limitations. Python standard library only.
"""
import argparse
import csv
import math

REQUIRED = ["code", "name", "industry", "as_of_date", "report_date", "source", "audit_opinion", "regulatory_flag", "revenue_3y_cagr_pct", "profit_3y_cagr_pct", "ocf_3y_sum", "profit_3y_sum", "receivables_growth_pct", "revenue_growth_pct", "inventory_growth_pct", "short_debt", "cash_unrestricted", "interest_expense", "ebit", "market_cap", "pe_ttm", "turnover_20d_pct", "rel_volume_20d", "relative_return_20d_pct"]


def num(row, key):
    value = (row.get(key) or "").strip()
    if value.lower() in {"", "na", "n/a", "null", "none"}:
        return None
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except ValueError:
        return None


def pct_rank(values, value):
    vals = sorted(x for x in values if x is not None)
    if value is None or not vals:
        return None
    return round(100 * sum(x <= value for x in vals) / len(vals), 1)


def screen(rows):
    industry_rows = {}
    for r in rows:
        industry_rows.setdefault((r.get("industry") or "未分类").strip(), []).append(r)
    out = []
    for r in rows:
        missing = [k for k in REQUIRED if not (r.get(k) or "").strip()]
        flags, severe = [], []
        audit = (r.get("audit_opinion") or "").strip().lower()
        reg = (r.get("regulatory_flag") or "").strip().lower()
        if audit and audit not in {"标准无保留", "unqualified", "clean"}:
            severe.append("审计意见需核查")
        if reg in {"yes", "是", "1", "true", "重大"}:
            severe.append("监管/重大事项标记")
        ocf, profit = num(r, "ocf_3y_sum"), num(r, "profit_3y_sum")
        if ocf is not None and profit is not None and profit > 0 and ocf < 0:
            flags.append("三年利润为正但经营现金流为负")
        elif ocf is not None and profit is not None and profit > 0 and ocf / profit < 0.5:
            flags.append("三年经营现金流低于利润一半")
        ar, rev = num(r, "receivables_growth_pct"), num(r, "revenue_growth_pct")
        if ar is not None and rev is not None and ar - rev >= 20:
            flags.append("应收增速高于收入至少20个百分点")
        inv = num(r, "inventory_growth_pct")
        if inv is not None and rev is not None and inv - rev >= 20:
            flags.append("存货增速高于收入至少20个百分点")
        debt, cash = num(r, "short_debt"), num(r, "cash_unrestricted")
        if debt is not None and cash is not None and debt > 0 and cash / debt < 0.5:
            flags.append("非受限现金低于短债一半")
        ebit, interest = num(r, "ebit"), num(r, "interest_expense")
        if ebit is not None and interest is not None and interest > 0 and ebit / interest < 1.5:
            flags.append("EBIT利息保障倍数低于1.5")
        if missing:
            status = "数据不足/待补齐"
        elif severe:
            status = "重大事项/优先核查"
        elif len(flags) >= 2:
            status = "多项风险信号/待核查"
        elif flags:
            status = "单项风险信号/待核查"
        else:
            status = "通过粗筛（非买入结论）"
        peers = industry_rows.get((r.get("industry") or "未分类").strip(), [])
        pe = num(r, "pe_ttm")
        heat = []
        rv, relvol, relret = num(r, "turnover_20d_pct"), num(r, "rel_volume_20d"), num(r, "relative_return_20d_pct")
        if relvol is not None and relvol >= 1.5:
            heat.append("成交量升温")
        if rv is not None and rv >= 10:
            heat.append("换手偏高（核对行业与流通盘）")
        if relret is not None and relret >= 10:
            heat.append("20日相对强势")
        if relret is not None and relret <= -10 and relvol is not None and relvol >= 1.5:
            heat.append("放量相对走弱")
        out.append({"code": r.get("code", ""), "name": r.get("name", ""), "industry": r.get("industry", ""), "status": status, "risk_flags": "；".join(severe + flags) or "无规则触发（不代表无风险）", "revenue_3y_cagr_pct": r.get("revenue_3y_cagr_pct", ""), "profit_3y_cagr_pct": r.get("profit_3y_cagr_pct", ""), "pe_ttm": r.get("pe_ttm", ""), "industry_pe_percentile": pct_rank([num(p, "pe_ttm") for p in peers], pe), "heat_signals": "；".join(heat) or "未触发热度规则/数据不足", "data_gaps": "；".join(missing), "source": r.get("source", ""), "report_date": r.get("report_date", ""), "as_of_date": r.get("as_of_date", "")})
    return out


def main():
    ap = argparse.ArgumentParser(description="Transparent first-pass A-share screen")
    ap.add_argument("input_csv", help="CSV containing the documented fields")
    ap.add_argument("output_csv", help="Path for screening result CSV")
    args = ap.parse_args()
    with open(args.input_csv, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise SystemExit("Input CSV must include a header row.")
        rows = list(reader)
    result = screen(rows)
    fields = list(result[0]) if result else ["code", "name", "status", "risk_flags", "data_gaps"]
    with open(args.output_csv, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(result)
    print(f"Processed {len(result)} rows; wrote {args.output_csv}")
    print("Reminder: flags are research triage, not fraud findings or investment advice.")

if __name__ == "__main__":
    main()

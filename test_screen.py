import importlib.util
import pathlib
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "screen_v1.py"
spec = importlib.util.spec_from_file_location("screen_v1", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

BASE = {
    "code": "000001", "name": "Example", "industry": "Group A",
    "as_of_date": "2026-12-27", "report_date": "2026-10-30", "source": "test",
    "audit_opinion": "标准无保留", "regulatory_flag": "否",
    "revenue_3y_cagr_pct": "8", "profit_3y_cagr_pct": "10",
    "ocf_3y_sum": "90", "profit_3y_sum": "100",
    "receivables_growth_pct": "10", "revenue_growth_pct": "10",
    "inventory_growth_pct": "10", "short_debt": "100",
    "cash_unrestricted": "90", "interest_expense": "10", "ebit": "30",
    "market_cap": "1000", "pe_ttm": "20", "turnover_20d_pct": "2",
    "rel_volume_20d": "0.9", "relative_return_20d_pct": "2"
}

class ScreenTests(unittest.TestCase):
    def test_clean_row_passes_coarse_screen(self):
        result = mod.screen([BASE])[0]
        self.assertTrue(result["status"].startswith("通过粗筛"))
        self.assertEqual(result["data_gaps"], "")

    def test_missing_data_is_not_passed(self):
        row = dict(BASE)
        row["pe_ttm"] = ""
        result = mod.screen([row])[0]
        self.assertEqual(result["status"], "数据不足/待补齐")
        self.assertIn("pe_ttm", result["data_gaps"])

    def test_multiple_signals_are_reviewed(self):
        row = dict(BASE, ocf_3y_sum="-1", receivables_growth_pct="40", inventory_growth_pct="50")
        result = mod.screen([row])[0]
        self.assertEqual(result["status"], "多项风险信号/待核查")

    def test_heat_is_separate(self):
        row = dict(BASE, rel_volume_20d="2", turnover_20d_pct="12", relative_return_20d_pct="15")
        result = mod.screen([row])[0]
        self.assertIn("成交量升温", result["heat_signals"])
        self.assertTrue(result["status"].startswith("通过粗筛"))

if __name__ == "__main__":
    unittest.main()

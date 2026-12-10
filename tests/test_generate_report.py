# tests/test_generate_report.py
from generate_report import build_report


def test_build_report_creates_index(sample_csv, tmp_path):
    out_dir = tmp_path / "site"
    index = build_report(sample_csv, out_dir)

    assert index == out_dir / "index.html"
    html = index.read_text(encoding="utf-8")
    assert "<h1>OrderLab Report</h1>" in html
    assert "Revenue: 35,000 KRW" in html


def test_sample_orders_revenue_regression(tmp_path):
    # 회귀 테스트: 배포되는 실제 샘플 데이터의 매출 값이 바뀌면 실패한다
    index = build_report("data/sample_orders.csv", tmp_path / "site")
    assert "Revenue: 121,999 KRW" in index.read_text(encoding="utf-8")

# generate_report.py
from pathlib import Path

from orderlab.csv_report import revenue_from_csv


def build_report(csv_path: str | Path, out_dir: str | Path) -> Path:
    """CSV 매출을 집계해 out_dir/index.html 정적 보고서를 만든다."""
    revenue = revenue_from_csv(csv_path)
    site = Path(out_dir)
    site.mkdir(parents=True, exist_ok=True)
    index = site / "index.html"
    index.write_text(
        "<!DOCTYPE html>\n"
        '<html lang="ko"><head><meta charset="utf-8">'
        "<title>OrderLab Report</title></head>\n"
        f"<body><h1>OrderLab Report</h1><p>Revenue: {revenue:,} KRW</p></body>"
        "</html>\n",
        encoding="utf-8",
    )
    return index


if __name__ == "__main__":
    path = build_report("data/sample_orders.csv", "site")
    print(f"generated {path}")

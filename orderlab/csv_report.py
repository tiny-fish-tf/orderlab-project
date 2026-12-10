# orderlab/csv_report.py
import csv
from pathlib import Path


def revenue_from_csv(path: str | Path) -> int:
    """CSV(price, quantity 열)의 매출 합계를 반환한다.

    - 파일이 없으면 FileNotFoundError
    - 숫자로 바꿀 수 없는 값이 있으면 ValueError
    """
    with open(path, encoding="utf-8", newline="") as f:
        rows = csv.DictReader(f)
        return sum(int(row["price"]) * int(row["quantity"]) for row in rows)

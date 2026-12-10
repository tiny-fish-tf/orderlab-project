# orderlab-project

Ruff · pytest · GitHub Actions 로 만드는 OrderLab CI/CD 실습 프로젝트.

| Level | 기능 | 파일 | pytest 핵심 |
| --- | --- | --- | --- |
| 1 | 가격 × 수량 계산 | `orderlab/pricing.py` | assert / 수집 규칙 |
| 2 | 할인 · 배송 규칙 | `orderlab/pricing.py` | raises / parametrize / 경계값 |
| 3 | CSV 매출 집계 | `orderlab/csv_report.py` | tmp_path / fixture / coverage |
| 4 | 주문 관리 API | `orderlab/api.py` | TestClient / 201·404·422 |
| 5 | 정적 통계 보고서 | `generate_report.py` | 회귀 테스트 / Pages 배포 |

## 실행 방법

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS / Linux:      source .venv/bin/activate
python -m pip install -r requirements-dev.txt

ruff check .                 # 정적 분석
ruff format --check .        # 포맷 검사 (수정: ruff format .)
python -m pytest -q          # 테스트
python -m pytest --cov=orderlab --cov-report=term-missing   # 커버리지
python generate_report.py    # site/index.html 생성
```

## CI/CD (`.github/workflows/ci-cd.yml`)

- **lint**: `ruff check` + `ruff format --check`
- **test**: Ubuntu / Windows matrix 에서 pytest + coverage, `coverage.xml` 을 artifact 로 업로드
- **deploy**: `main` 에 push 되고 lint · test 가 모두 성공한 경우에만 `site/` 를 GitHub Pages 로 배포
  (Pull Request 에서는 deploy 가 실행되지 않음)

Pages 사용 전 설정: **Settings → Pages → Build and deployment → Source: GitHub Actions**

## 실패 재현 기록

| 상황 | 재현 방법 | 결과 | 해결 |
| --- | --- | --- | --- |
| pytest 실패 | `test_subtotal_normal` 기댓값을 `30_000` 으로 변경 | `assert 20000 == 30000` | 기댓값을 `20_000` 으로 수정 |
| 경계값 버그 | 배송 조건 `amount < 50_000` → `amount <= 50_000` | `test_final_total[50000-1-0-50000]` FAIL | 조건문 원복 |
| Ruff 실패 | 사용하지 않는 `import os` 추가 | `F401 'os' imported but unused` | import 제거 (`ruff check . --fix`) |
| 배포 차단 | 테스트를 깨뜨린 채 main 에 push | test job FAIL → deploy job 건너뜀 | 테스트 수정 후 재push |

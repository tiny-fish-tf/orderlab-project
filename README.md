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

## 실습 결과

### 결과물

| 항목 | 링크 / 값 |
| --- | --- |
| 저장소 | https://github.com/tiny-fish-tf/orderlab-project |
| Pages 배포 URL | https://tiny-fish-tf.github.io/orderlab-project/ (`Revenue: 121,999 KRW`) |
| Pull Request | [#1 Level 2-5](https://github.com/tiny-fish-tf/orderlab-project/pull/1) |
| 로컬 검증 | `ruff check` · `ruff format --check` PASS, pytest **37 passed**, 커버리지 **100%** |

### 테스트 구성

| 파일 | 테스트 수 | 정상 | 예외 | 경계값 / 기타 |
| --- | --- | --- | --- | --- |
| `tests/test_pricing.py` | 18 | 10,000 × 2 = 20,000 | 음수 입력, 할인율 -1% / 101% | 49,999 / 50,000 / 50,001원, 할인율 0 / 100%, 0원 주문 |
| `tests/test_csv_report.py` | 8 | 35,000원 집계 | 없는 파일, 숫자 변환 실패 | 빈 CSV, fixture 격리 확인 |
| `tests/test_api.py` | 9 | 201 생성 / 200 조회 | 422 (수량 0, 음수, 누락, 타입), 404 | 테스트 간 상태 격리 |
| `tests/test_generate_report.py` | 2 | `site/index.html` 생성 | – | 샘플 데이터 매출 회귀 테스트 |

### CI/CD 실행 기록

| # | 상황 | 커밋 | 결과 | 실행 로그 |
| --- | --- | --- | --- | --- |
| 1 | Level 1: 사용하지 않는 `import os` | `de3bbe8` | ❌ `ruff check .` 실패 | [run](https://github.com/tiny-fish-tf/orderlab-project/actions/runs/44654315705) |
| 2 | Level 1: 포맷 미적용 | `eb2609d` | ❌ `ruff format --check .` 실패 | [run](https://github.com/tiny-fish-tf/orderlab-project/actions/runs/44654970499) |
| 3 | Level 1: 기댓값을 `30_000` 으로 잘못 작성 | `aaa149f` | ❌ pytest 실패 (`assert 20000 == 30000`) | [run](https://github.com/tiny-fish-tf/orderlab-project/actions/runs/44655916097) |
| 4 | PR #1 (feature/level2-5 → main) | `da22f16` | ✅ lint · test 통과, **deploy 실행 안 됨** | [run](https://github.com/tiny-fish-tf/orderlab-project/actions/runs/48517554932) |
| 5 | PR #1 main 병합 | `63228f3` | ✅ lint · test 통과 → **deploy 성공** | [run](https://github.com/tiny-fish-tf/orderlab-project/actions/runs/48517614650) |
| 6 | 배송 조건 `<` → `<=` 버그를 main 에 push | `1b6f4a6` | ❌ test 실패 → **deploy skipped** | [run](https://github.com/tiny-fish-tf/orderlab-project/actions/runs/48519212816) |
| 7 | 버그 revert 후 push | `d57161b` | ✅ lint · test 통과 → **deploy 성공** | [run](https://github.com/tiny-fish-tf/orderlab-project/actions/runs/48519996068) |

### 실패 재현과 해결

| 상황 | 원인 | 결과 | 해결 |
| --- | --- | --- | --- |
| Ruff lint 실패 | 사용하지 않는 `import os` | `F401 'os' imported but unused` | import 제거 (`ruff check . --fix`) |
| Ruff format 실패 | 포맷이 맞지 않는 코드 | `Would reformat: ...` | 로컬에서 `ruff format .` 후 커밋 |
| pytest 실패 | `test_subtotal_normal` 기댓값 `30_000` | `assert 20000 == 30000` | 기댓값을 `20_000` 으로 수정 |
| 경계값 버그 | 배송 조건 `amount < 50_000` → `amount <= 50_000` | `test_final_total[50000-1-0-50000]` FAIL (53,000 ≠ 50,000) | 조건문 원복 (revert) |
| 배포 차단 | 위 경계값 버그를 main 에 push | test (ubuntu) FAIL, test (windows) 는 fail-fast 로 취소, deploy skipped | revert 커밋 push 후 재배포 |

### 배포 조건 정리

- **Pull Request**: `lint` + `test` 만 실행되고 `deploy` 는 실행되지 않는다 (`if: github.event_name == 'push'`).
- **main push**: `needs: [lint, test]` 이므로 두 job 이 모두 성공해야 `deploy` 가 실행된다.
- 테스트가 하나라도 실패하면 배포는 건너뛰어지고 기존 Pages 버전이 그대로 유지된다.
- 슬라이드 44 의 `github.event_name == "push"` 는 큰따옴표 때문에 표현식 오류가 나므로 작은따옴표로 작성했다.

### 참고

- pytest 실행 시 `httpx` 를 쓰는 `starlette.testclient` 의 deprecation 경고가 1건 나오지만, 테스트 결과에는 영향이 없다.

# PoC 설계 — `semi/cli` MVC 구조 축소판

## 문서 정보

| 항목 | 내용 |
|---|---|
| 문서 목적 | [`2026-07-15-cli-design.md`](2026-07-15-cli-design.md)가 정의한 콘솔 MVC 구조(View/Controller 분리, Protocol 기반 디스패치, 단일 지점 예외 처리)를 실제로 동작하는 최소 PoC로 검증한다. 실제 도메인 서비스/DB 대신 in-memory mock을 사용한다. |
| 근거 문서 | `2026-07-15-cli-design.md` |
| 작성일 | 2026-07-15 |

## 1. 범위

원 스펙의 5개 메뉴 중 "시료 관리" 하나만 구현한다. 목적은 도메인 완성도가 아니라 **View/Controller/menu_loop 분리와 단일 지점 예외 처리가 실제로 동작하는지**를 보여주는 것이다.

포함:
- `MenuController` Protocol + `main_loop` (단일 지점 예외 처리)
- `SampleMenuController` (등록/조회/검색/뒤로가기)
- `views.py` 순수 렌더링/입력 함수
- `SampleService` in-memory mock (중복 등록 시 `DomainError`, 검색 결과 없을 시 `NotFoundError` 발생 — 예외 전파 경로 시연용)
- `Ctrl+C` / "종료" 메뉴를 통한 정상 종료

제외 (YAGNI): 실제 DB/SQLite, 트랜잭션, 백그라운드 워커, Order/Monitoring/Production/Release 4개 Controller, 외부 CLI 라이브러리.

## 2. 모듈 레이아웃

```
poc/
├── app.py          # 조립: SampleService 생성 → SampleMenuController 1개 → main_loop 호출
├── menu_loop.py    # MenuController Protocol, main_loop (단일 지점 예외 처리)
├── controllers.py  # SampleMenuController
├── views.py        # 렌더링/입력 함수
├── services.py     # SampleService (in-memory list)
└── domain.py       # Sample dataclass, DomainError, NotFoundError
```

## 3. 도메인/서비스 (mock)

```python
@dataclass
class Sample:
    sample_id: str
    name: str
    avg_production_seconds: int
    yield_rate: float

class DomainError(Exception): ...
class NotFoundError(Exception): ...

class SampleService:
    def __init__(self): self._samples: dict[str, Sample] = {}
    def register(self, **data) -> Sample: ...      # 중복 sample_id -> DomainError
    def list_all(self) -> list[Sample]: ...
    def search_by_name(self, query: str) -> list[Sample]: ...  # 결과 없음 -> NotFoundError
```

## 4. 흐름 검증 시나리오

1. 메인 메뉴 → "시료 관리" 선택 → 서브메뉴 진입
2. 등록 → 동일 `sample_id` 재등록 시도 → `DomainError` 발생 → `main_loop`까지 전파되어 `[오류] ...` 출력 확인
3. 조회 → 등록된 시료 목록 출력 확인
4. 검색 → 존재하지 않는 이름 검색 → `NotFoundError` 전파 → `[조회 실패] ...` 출력 확인
5. 뒤로가기 → 메인 메뉴 복귀 → "종료" 선택 → 정상 종료
6. (수동 확인) 서브메뉴 중 `Ctrl+C` → `KeyboardInterrupt`로 정상 종료

## 5. 에러 처리 원칙

원 스펙 §2와 동일: `SampleMenuController.run()`은 `DomainError`/`NotFoundError`를 잡지 않고 그대로 전파하며, `main_loop`의 dispatch 지점 한 곳에서만 catch한다.

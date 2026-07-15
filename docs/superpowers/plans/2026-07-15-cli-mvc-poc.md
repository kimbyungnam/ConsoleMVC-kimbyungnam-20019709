# CLI MVC PoC Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a working console app that proves out the MVC structure from `docs/superpowers/specs/2026-07-15-cli-design.md` — Protocol-based Controller dispatch, View/Controller separation, and single-point exception handling — using an in-memory "sample management" mock instead of real services/DB.

**Architecture:** Five small modules under `poc/`: `domain.py` (dataclass + exceptions), `services.py` (in-memory mock service), `views.py` (pure print/input functions), `menu_loop.py` (Protocol + main loop with single-point exception handling), `controllers.py` (one `SampleMenuController`), wired together in `app.py`. Each module is tested independently except `app.py` and the interactive parts of `views.py` (manually verified — they only wrap `print`/`input`).

**Tech Stack:** Python 3.14 stdlib only (`dataclasses`, `typing.Protocol`), `pytest` for tests (dev-only dependency, installed into the existing `.venv`).

## Global Constraints

- No external runtime dependencies — stdlib only (per `2026-07-15-cli-mvc-poc-design.md` §1 "제외").
- Controllers never catch `DomainError`/`NotFoundError` — only `menu_loop.main_loop`'s dispatch point catches them (spec §2, §5).
- `views.py` functions must not call service or domain logic — only `print`/`input` and rendering (spec §1 "View").
- Use the existing `.venv` at `C:\reviewer\work\ConsoleMVC\.venv` for all Python/pip commands.

---

### Task 1: Domain types (`domain.py`)

**Files:**
- Create: `poc/domain.py`
- Test: `poc/tests/test_domain.py`

**Interfaces:**
- Consumes: nothing
- Produces: `Sample` dataclass with fields `sample_id: str`, `name: str`, `avg_production_seconds: int`, `yield_rate: float`; `DomainError(Exception)`; `NotFoundError(Exception)` — used by `services.py` (Task 2) and `menu_loop.py` (Task 3).

- [ ] **Step 1: Install pytest into the venv**

Run: `"C:/reviewer/work/ConsoleMVC/.venv/Scripts/pip.exe" install pytest`
Expected: pytest installs successfully (prints "Successfully installed pytest-...").

- [ ] **Step 2: Write the failing test**

Create `poc/tests/test_domain.py`:

```python
from poc.domain import Sample, DomainError, NotFoundError


def test_sample_holds_fields():
    sample = Sample(
        sample_id="S1",
        name="Widget",
        avg_production_seconds=120,
        yield_rate=0.95,
    )
    assert sample.sample_id == "S1"
    assert sample.name == "Widget"
    assert sample.avg_production_seconds == 120
    assert sample.yield_rate == 0.95


def test_domain_error_is_exception():
    assert issubclass(DomainError, Exception)


def test_not_found_error_is_exception():
    assert issubclass(NotFoundError, Exception)
```

- [ ] **Step 3: Run test to verify it fails**

Run: `"C:/reviewer/work/ConsoleMVC/.venv/Scripts/python.exe" -m pytest poc/tests/test_domain.py -v`
Expected: FAIL/ERROR with `ModuleNotFoundError: No module named 'poc.domain'` (or `poc`).

- [ ] **Step 4: Write minimal implementation**

Create `poc/__init__.py` (empty file) and `poc/tests/__init__.py` (empty file).

Create `poc/domain.py`:

```python
from dataclasses import dataclass


@dataclass
class Sample:
    sample_id: str
    name: str
    avg_production_seconds: int
    yield_rate: float


class DomainError(Exception):
    """Raised when a domain rule is violated (e.g. duplicate sample_id)."""


class NotFoundError(Exception):
    """Raised when a lookup finds no matching records."""
```

- [ ] **Step 5: Run test to verify it passes**

Run: `"C:/reviewer/work/ConsoleMVC/.venv/Scripts/python.exe" -m pytest poc/tests/test_domain.py -v`
Expected: 3 passed.

- [ ] **Step 6: Commit**

```bash
git add poc/__init__.py poc/domain.py poc/tests/__init__.py poc/tests/test_domain.py
git commit -m "feat: add PoC domain types (Sample, DomainError, NotFoundError)"
```

---

### Task 2: In-memory `SampleService` (`services.py`)

**Files:**
- Create: `poc/services.py`
- Test: `poc/tests/test_services.py`

**Interfaces:**
- Consumes: `poc.domain.Sample`, `poc.domain.DomainError`, `poc.domain.NotFoundError` (Task 1)
- Produces: `SampleService` with:
  - `register(sample_id: str, name: str, avg_production_seconds: int, yield_rate: float) -> Sample` — raises `DomainError` if `sample_id` already registered
  - `list_all() -> list[Sample]` — returns samples in registration order
  - `search_by_name(query: str) -> list[Sample]` — case-insensitive substring match; raises `NotFoundError` if no match
  - Used by `controllers.py` (Task 4).

- [ ] **Step 1: Write the failing tests**

Create `poc/tests/test_services.py`:

```python
import pytest

from poc.domain import DomainError, NotFoundError
from poc.services import SampleService


def make_service_with_one_sample():
    service = SampleService()
    service.register(
        sample_id="S1",
        name="Widget",
        avg_production_seconds=120,
        yield_rate=0.95,
    )
    return service


def test_register_returns_sample():
    service = SampleService()
    sample = service.register(
        sample_id="S1",
        name="Widget",
        avg_production_seconds=120,
        yield_rate=0.95,
    )
    assert sample.sample_id == "S1"
    assert sample.name == "Widget"


def test_register_duplicate_id_raises_domain_error():
    service = make_service_with_one_sample()
    with pytest.raises(DomainError):
        service.register(
            sample_id="S1",
            name="Other",
            avg_production_seconds=60,
            yield_rate=0.5,
        )


def test_list_all_returns_registered_samples_in_order():
    service = SampleService()
    service.register(sample_id="S1", name="A", avg_production_seconds=1, yield_rate=0.1)
    service.register(sample_id="S2", name="B", avg_production_seconds=2, yield_rate=0.2)
    samples = service.list_all()
    assert [s.sample_id for s in samples] == ["S1", "S2"]


def test_list_all_empty_when_no_samples():
    service = SampleService()
    assert service.list_all() == []


def test_search_by_name_case_insensitive_substring_match():
    service = make_service_with_one_sample()
    results = service.search_by_name("wid")
    assert len(results) == 1
    assert results[0].sample_id == "S1"


def test_search_by_name_raises_not_found_when_no_match():
    service = make_service_with_one_sample()
    with pytest.raises(NotFoundError):
        service.search_by_name("nonexistent")
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `"C:/reviewer/work/ConsoleMVC/.venv/Scripts/python.exe" -m pytest poc/tests/test_services.py -v`
Expected: FAIL/ERROR with `ModuleNotFoundError: No module named 'poc.services'`.

- [ ] **Step 3: Write minimal implementation**

Create `poc/services.py`:

```python
from poc.domain import DomainError, NotFoundError, Sample


class SampleService:
    def __init__(self) -> None:
        self._samples: dict[str, Sample] = {}

    def register(
        self,
        sample_id: str,
        name: str,
        avg_production_seconds: int,
        yield_rate: float,
    ) -> Sample:
        if sample_id in self._samples:
            raise DomainError(f"이미 등록된 시료 ID입니다: {sample_id}")
        sample = Sample(
            sample_id=sample_id,
            name=name,
            avg_production_seconds=avg_production_seconds,
            yield_rate=yield_rate,
        )
        self._samples[sample_id] = sample
        return sample

    def list_all(self) -> list[Sample]:
        return list(self._samples.values())

    def search_by_name(self, query: str) -> list[Sample]:
        query_lower = query.lower()
        results = [
            sample
            for sample in self._samples.values()
            if query_lower in sample.name.lower()
        ]
        if not results:
            raise NotFoundError(f"검색 결과가 없습니다: {query}")
        return results
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `"C:/reviewer/work/ConsoleMVC/.venv/Scripts/python.exe" -m pytest poc/tests/test_services.py -v`
Expected: 6 passed.

- [ ] **Step 5: Commit**

```bash
git add poc/services.py poc/tests/test_services.py
git commit -m "feat: add in-memory SampleService mock"
```

---

### Task 3: `MenuController` Protocol and `main_loop` (`menu_loop.py`)

**Files:**
- Create: `poc/menu_loop.py`
- Test: `poc/tests/test_menu_loop.py`

**Interfaces:**
- Consumes: `poc.domain.DomainError`, `poc.domain.NotFoundError` (Task 1)
- Produces:
  - `MenuController` Protocol: `label: str` attribute, `run() -> None` method
  - `main_loop(controllers: list[MenuController], render_main_menu: Callable[[list[str]], int | str]) -> None` — loops calling `render_main_menu`, dispatches to `controllers[choice].run()`, catches `DomainError`/`NotFoundError` at that single point, prints `[오류] {e}` / `[조회 실패] {e}`, exits when `render_main_menu` returns `"exit"`.
  - Used by `app.py` (Task 5). Note: `render_main_menu` is passed in as a parameter (rather than imported from `views`) specifically so this task's tests can inject a fake and stay decoupled from `views.py`'s real `input()`/`print()` calls.

- [ ] **Step 1: Write the failing tests**

Create `poc/tests/test_menu_loop.py`:

```python
from poc.domain import DomainError, NotFoundError
from poc.menu_loop import main_loop


class FakeController:
    def __init__(self, label, run_fn=None):
        self.label = label
        self._run_fn = run_fn or (lambda: None)
        self.run_calls = 0

    def run(self):
        self.run_calls += 1
        self._run_fn()


def test_main_loop_exits_immediately_when_render_returns_exit():
    controller = FakeController("A")
    main_loop([controller], render_main_menu=lambda labels: "exit")
    assert controller.run_calls == 0


def test_main_loop_dispatches_to_chosen_controller():
    controller_a = FakeController("A")
    controller_b = FakeController("B")
    choices = iter([1, "exit"])
    main_loop(
        [controller_a, controller_b],
        render_main_menu=lambda labels: next(choices),
    )
    assert controller_a.run_calls == 0
    assert controller_b.run_calls == 1


def test_main_loop_catches_domain_error_and_continues(capsys):
    def raise_domain_error():
        raise DomainError("중복된 ID")

    controller = FakeController("A", run_fn=raise_domain_error)
    choices = iter([0, "exit"])
    main_loop([controller], render_main_menu=lambda labels: next(choices))
    assert controller.run_calls == 1
    captured = capsys.readouterr()
    assert "[오류] 중복된 ID" in captured.out


def test_main_loop_catches_not_found_error_and_continues(capsys):
    def raise_not_found():
        raise NotFoundError("결과 없음")

    controller = FakeController("A", run_fn=raise_not_found)
    choices = iter([0, "exit"])
    main_loop([controller], render_main_menu=lambda labels: next(choices))
    assert controller.run_calls == 1
    captured = capsys.readouterr()
    assert "[조회 실패] 결과 없음" in captured.out
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `"C:/reviewer/work/ConsoleMVC/.venv/Scripts/python.exe" -m pytest poc/tests/test_menu_loop.py -v`
Expected: FAIL/ERROR with `ModuleNotFoundError: No module named 'poc.menu_loop'`.

- [ ] **Step 3: Write minimal implementation**

Create `poc/menu_loop.py`:

```python
from typing import Callable, Protocol

from poc.domain import DomainError, NotFoundError


class MenuController(Protocol):
    label: str

    def run(self) -> None: ...


def main_loop(
    controllers: list[MenuController],
    render_main_menu: Callable[[list[str]], int | str],
) -> None:
    while True:
        choice = render_main_menu([c.label for c in controllers])
        if choice == "exit":
            break
        try:
            controllers[choice].run()
        except DomainError as e:
            print(f"[오류] {e}")
        except NotFoundError as e:
            print(f"[조회 실패] {e}")
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `"C:/reviewer/work/ConsoleMVC/.venv/Scripts/python.exe" -m pytest poc/tests/test_menu_loop.py -v`
Expected: 4 passed.

- [ ] **Step 5: Commit**

```bash
git add poc/menu_loop.py poc/tests/test_menu_loop.py
git commit -m "feat: add MenuController Protocol and main_loop with single-point exception handling"
```

---

### Task 4: Views and `SampleMenuController` (`views.py`, `controllers.py`)

**Files:**
- Create: `poc/views.py`
- Create: `poc/controllers.py`
- Test: `poc/tests/test_controllers.py`

**Interfaces:**
- Consumes: `poc.services.SampleService` (Task 2), `poc.domain.Sample` (Task 1)
- Produces:
  - `views.render_main_menu(labels: list[str]) -> int | str` — prints numbered menu + "0. 종료", reads input, returns index into `labels` or `"exit"`.
  - `views.render_sample_menu() -> str` — prints submenu, returns `"register" | "list" | "search" | "back"`.
  - `views.prompt_sample_registration() -> dict` — prompts for `sample_id`, `name`, `avg_production_seconds` (int), `yield_rate` (float), returns dict with those keys.
  - `views.prompt_search_query() -> str` — prompts for a search string.
  - `views.render_sample_list(samples: list[Sample]) -> None` — prints each sample's fields.
  - `views.render_sample_registered(sample: Sample) -> None` — prints confirmation.
  - `controllers.SampleMenuController(sample_service: SampleService)` with `label = "시료 관리"` and `run() -> None` implementing the submenu loop from spec §3, calling `views.*` for all I/O and never catching `DomainError`/`NotFoundError`.
  - Used by `app.py` (Task 5). Only `SampleMenuController.run()`'s dispatch logic is unit tested here (with `views` monkeypatched); the real `views.py` I/O functions are verified manually in Task 5's manual walkthrough since they wrap `print`/`input` directly.

- [ ] **Step 1: Write the failing tests**

Create `poc/tests/test_controllers.py`:

```python
from unittest.mock import patch

from poc.controllers import SampleMenuController
from poc.services import SampleService


def test_label_is_sample_management():
    controller = SampleMenuController(SampleService())
    assert controller.label == "시료 관리"


def test_run_registers_sample_then_returns_on_back():
    service = SampleService()
    controller = SampleMenuController(service)
    choices = iter(["register", "back"])
    registration_data = {
        "sample_id": "S1",
        "name": "Widget",
        "avg_production_seconds": 120,
        "yield_rate": 0.95,
    }
    with (
        patch("poc.controllers.views.render_sample_menu", side_effect=lambda: next(choices)),
        patch("poc.controllers.views.prompt_sample_registration", return_value=registration_data),
        patch("poc.controllers.views.render_sample_registered") as mock_render_registered,
    ):
        controller.run()
    assert service.list_all()[0].sample_id == "S1"
    mock_render_registered.assert_called_once()


def test_run_lists_samples():
    service = SampleService()
    service.register(sample_id="S1", name="Widget", avg_production_seconds=1, yield_rate=0.1)
    controller = SampleMenuController(service)
    choices = iter(["list", "back"])
    with (
        patch("poc.controllers.views.render_sample_menu", side_effect=lambda: next(choices)),
        patch("poc.controllers.views.render_sample_list") as mock_render_list,
    ):
        controller.run()
    mock_render_list.assert_called_once()
    (samples_arg,) = mock_render_list.call_args.args
    assert samples_arg[0].sample_id == "S1"


def test_run_searches_samples():
    service = SampleService()
    service.register(sample_id="S1", name="Widget", avg_production_seconds=1, yield_rate=0.1)
    controller = SampleMenuController(service)
    choices = iter(["search", "back"])
    with (
        patch("poc.controllers.views.render_sample_menu", side_effect=lambda: next(choices)),
        patch("poc.controllers.views.prompt_search_query", return_value="wid"),
        patch("poc.controllers.views.render_sample_list") as mock_render_list,
    ):
        controller.run()
    mock_render_list.assert_called_once()


def test_run_propagates_domain_error_from_register():
    from poc.domain import DomainError

    service = SampleService()
    service.register(sample_id="S1", name="Widget", avg_production_seconds=1, yield_rate=0.1)
    controller = SampleMenuController(service)
    registration_data = {
        "sample_id": "S1",
        "name": "Duplicate",
        "avg_production_seconds": 1,
        "yield_rate": 0.1,
    }
    with (
        patch("poc.controllers.views.render_sample_menu", return_value="register"),
        patch("poc.controllers.views.prompt_sample_registration", return_value=registration_data),
    ):
        try:
            controller.run()
            assert False, "expected DomainError to propagate"
        except DomainError:
            pass
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `"C:/reviewer/work/ConsoleMVC/.venv/Scripts/python.exe" -m pytest poc/tests/test_controllers.py -v`
Expected: FAIL/ERROR with `ModuleNotFoundError: No module named 'poc.controllers'`.

- [ ] **Step 3: Write minimal implementation**

Create `poc/views.py`:

```python
from poc.domain import Sample


def render_main_menu(labels: list[str]) -> int | str:
    print("\n=== 메인 메뉴 ===")
    for i, label in enumerate(labels):
        print(f"{i + 1}. {label}")
    print("0. 종료")
    raw = input("선택: ").strip()
    if raw == "0":
        return "exit"
    return int(raw) - 1


def render_sample_menu() -> str:
    print("\n--- 시료 관리 ---")
    print("1. 등록")
    print("2. 조회")
    print("3. 검색")
    print("0. 뒤로가기")
    raw = input("선택: ").strip()
    return {"1": "register", "2": "list", "3": "search", "0": "back"}.get(raw, "back")


def prompt_sample_registration() -> dict:
    sample_id = input("시료 ID: ").strip()
    name = input("이름: ").strip()
    avg_production_seconds = int(input("평균 생산 시간(초): ").strip())
    yield_rate = float(input("수율(0~1): ").strip())
    return {
        "sample_id": sample_id,
        "name": name,
        "avg_production_seconds": avg_production_seconds,
        "yield_rate": yield_rate,
    }


def prompt_search_query() -> str:
    return input("검색할 이름: ").strip()


def render_sample_list(samples: list[Sample]) -> None:
    if not samples:
        print("(등록된 시료가 없습니다)")
        return
    for sample in samples:
        print(
            f"- {sample.sample_id} | {sample.name} | "
            f"평균 생산 시간: {sample.avg_production_seconds}초 | "
            f"수율: {sample.yield_rate:.2f}"
        )


def render_sample_registered(sample: Sample) -> None:
    print(f"등록 완료: {sample.sample_id} ({sample.name})")
```

Create `poc/controllers.py`:

```python
from poc import views
from poc.services import SampleService


class SampleMenuController:
    label = "시료 관리"

    def __init__(self, sample_service: SampleService) -> None:
        self._service = sample_service

    def run(self) -> None:
        while True:
            choice = views.render_sample_menu()
            if choice == "back":
                return
            elif choice == "register":
                data = views.prompt_sample_registration()
                sample = self._service.register(**data)
                views.render_sample_registered(sample)
            elif choice == "list":
                views.render_sample_list(self._service.list_all())
            elif choice == "search":
                query = views.prompt_search_query()
                views.render_sample_list(self._service.search_by_name(query))
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `"C:/reviewer/work/ConsoleMVC/.venv/Scripts/python.exe" -m pytest poc/tests/test_controllers.py -v`
Expected: 5 passed.

- [ ] **Step 5: Commit**

```bash
git add poc/views.py poc/controllers.py poc/tests/test_controllers.py
git commit -m "feat: add views and SampleMenuController"
```

---

### Task 5: Entry point (`app.py`) and manual verification

**Files:**
- Create: `poc/app.py`

**Interfaces:**
- Consumes: `poc.services.SampleService` (Task 2), `poc.controllers.SampleMenuController` (Task 4), `poc.menu_loop.main_loop`, `poc.views.render_main_menu` (Task 3)
- Produces: `main()` — the runnable entry point. Nothing downstream depends on this; it is the top of the call graph.

- [ ] **Step 1: Write `app.py`**

Create `poc/app.py`:

```python
from poc.controllers import SampleMenuController
from poc.menu_loop import MenuController, main_loop
from poc.services import SampleService
from poc.views import render_main_menu


def main() -> None:
    sample_service = SampleService()
    controllers: list[MenuController] = [
        SampleMenuController(sample_service),
    ]
    try:
        main_loop(controllers, render_main_menu=render_main_menu)
    except KeyboardInterrupt:
        print("\n종료합니다.")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run the full automated test suite**

Run: `"C:/reviewer/work/ConsoleMVC/.venv/Scripts/python.exe" -m pytest poc/tests/ -v`
Expected: all 18 tests pass (3 domain + 6 services + 4 menu_loop + 5 controllers).

- [ ] **Step 3: Manually walk through the scenario from the design doc**

Run: `"C:/reviewer/work/ConsoleMVC/.venv/Scripts/python.exe" -m poc.app`

Follow this exact input sequence and confirm the listed output at each point (from `2026-07-15-cli-mvc-poc-design.md` §4):

1. Input `1` → see "--- 시료 관리 ---" submenu.
2. Input `1` (등록) → enter `sample_id=S1`, `name=Widget`, `avg_production_seconds=120`, `yield_rate=0.95` → confirm "등록 완료: S1 (Widget)".
3. Input `1` (등록) again → enter `sample_id=S1` (duplicate), any other values → confirm the submenu loop exits with the error propagating up, and the main menu prints `[오류] 이미 등록된 시료 ID입니다: S1`.
4. From main menu, input `1` → `2` (조회) → confirm the "S1 | Widget | ..." line prints.
5. From submenu, input `3` (검색) → enter a name that does not exist (e.g. `zzz`) → confirm the error propagates and main menu prints `[조회 실패] 검색 결과가 없습니다: zzz`.
6. From main menu, input `1` → `0` (뒤로가기) → confirm return to main menu.
7. From main menu, input `0` (종료) → confirm the process exits cleanly with no traceback.
8. Run `poc.app` again and press `Ctrl+C` while at the main menu prompt → confirm "종료합니다." prints and the process exits cleanly with no traceback.

- [ ] **Step 4: Commit**

```bash
git add poc/app.py
git commit -m "feat: add PoC entry point wiring SampleService, SampleMenuController, and main_loop"
```

# ConsoleMVC

콘솔 앱에서 View/Controller를 분리하는 경량 MVC 구조의 PoC입니다. 설계 문서는 `docs/superpowers/specs/2026-07-15-cli-design.md`(전체 설계), `docs/superpowers/specs/2026-07-15-cli-mvc-poc-design.md`(이 PoC 범위)를 참고하세요.

Model은 `poc/domain.py`(도메인 객체)와 `poc/services.py`(in-memory mock 서비스)가, View는 `poc/views.py`(순수 출력/입력)가, Controller는 `poc/controllers.py`(흐름 제어)가 담당합니다. `poc/menu_loop.py`는 `Protocol` 기반으로 Controller를 디스패치하고, 예외(`DomainError`/`NotFoundError`)를 단 한 곳에서만 처리합니다.

## 요구 사항

- Python 3.14
- 외부 런타임 의존성 없음 (stdlib만 사용)

## 실행

```bash
.venv/Scripts/python.exe -m poc.app
```

메인 메뉴에서 "시료 관리"를 선택해 등록/조회/검색을 수행하고, `0`으로 뒤로가기/종료합니다.

## 테스트

```bash
.venv/Scripts/pip.exe install pytest   # 최초 1회
.venv/Scripts/python.exe -m pytest poc/tests/ -v
```

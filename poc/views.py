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

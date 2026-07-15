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

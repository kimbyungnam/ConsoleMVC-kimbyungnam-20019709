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

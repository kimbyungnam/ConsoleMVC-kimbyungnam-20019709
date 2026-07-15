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

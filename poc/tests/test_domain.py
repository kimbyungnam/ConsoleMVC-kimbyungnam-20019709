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

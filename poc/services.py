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

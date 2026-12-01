"""Класс-конвейер для последовательной обработки треков."""

from typing import Any, Callable, Iterator

Track = dict[str, Any]
TrackFilter = Callable[[list[Track]], list[Track]]

class MusicPipeline:
    """Конвейер для последовательного применения набора фильтров к списку треков"""

    def __init__(self, filters: list[TrackFilter]) -> None:
        self.filters: list[TrackFilter] = list(filters)

    def process(self, tracks: list[Track]) -> list[Track]:
        """Последовательно применяет все фильтры конвейера к списку треков"""
        current_tracks = list(tracks)
        for filter_func in self.filters:
            current_tracks = filter_func(current_tracks)
            print(f"Фильтр: {filter_func.__name__} | Промежуточный результат: {current_tracks}")
        return current_tracks

    def __len__(self) -> int:
        """Возвращает количество треков в конвейере"""
        return len(self.filters)

    def __iter__(self) -> Iterator[TrackFilter]:
        """Позволяет итерироваться по фильтрам конвейера"""
        return iter(self.filters)
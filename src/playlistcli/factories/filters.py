"""Фабрики фильтров и конвейер для музыкальных треков"""

from typing import Any, Callable

Track = dict[str, Any]
TrackFilter = Callable[[list[Track]], list[Track]]

def create_genre_filter(genre: str) -> TrackFilter:
    """Возвращает фильтр треков по указанному жанру"""

    def music_genre(music_list: list[Track]) -> list[Track]:
        return [track for track in music_list if track.get("genre") == genre]

    return music_genre

def create_duration_filter(max_seconds: int) -> TrackFilter:
    """Возвращает фильтр треков по, чья длительность не превышает max_seconds"""

    def music_duration(music_list: list[Track]) -> list[Track]:
        return [track for track in music_list if track.get("duration") <= max_seconds]

    return music_duration


def create_bpm_filter(min_bpm: int, max_bpm: int) -> TrackFilter:
    """Возвращает фильтр треков, чей BPM находится в диапазоне [min_bpm, max_bpm]"""

    def limit_bpm(music_list: list[Track]) -> list[Track]:
        return [track for track in music_list if min_bpm <= track.get("BPM") <= max_bpm]

    return limit_bpm


def create_pipeline(filters: list[TrackFilter]) -> TrackFilter:
    """Объединяет список фильтров в одну последовательную функцию"""

    def apply_filters(music_list: list[Track]) -> list[Track]:
        result = music_list
        for filter_func in filters:
            result = filter_func(result)
        return result

    return apply_filters
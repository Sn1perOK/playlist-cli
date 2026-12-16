"""Модульные тесты для фабрик фильтров (pytest)."""

import pytest
from playlistcli.factories import (
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
    create_pipeline,
)


@pytest.fixture
def sample_tracks() -> list[dict]:
    """Фикстура с тестовым набором музыкальных треков."""
    return [
        {"title": "T1", "genre": "Рок", "BPM": 135, "duration": 210},
        {"title": "T2", "genre": "Поп", "BPM": 120, "duration": 185},
        {"title": "T3", "genre": "Техно", "BPM": 95, "duration": 160},
        {"title": "T4", "genre": "Поп", "BPM": 140, "duration": 200},
    ]


@pytest.mark.parametrize(
    "genre, expected_count",
    [
        ("Рок", 1),
        ("Поп", 2),
        ("Техно", 1),
        ("Джаз", 0),
    ],
)
def test_genre_filter_parametrized(
    genre: str, expected_count: int, sample_tracks: list[dict]
) -> None:
    """Параметризованный тест фильтрации треков по жанру."""
    genre_filter = create_genre_filter(genre)
    result = genre_filter(sample_tracks)
    assert len(result) == expected_count
    assert all(track["genre"] == genre for track in result)


def test_duration_filter_leaves_short_tracks(sample_tracks: list[dict]) -> None:
    """Фильтр длительности оставляет треки не длиннее max_seconds (включая границу)."""
    duration_filter = create_duration_filter(200)
    result = duration_filter(sample_tracks)
    assert len(result) == 3
    assert [t["title"] for t in result] == ["T2", "T3", "T4"]


def test_bpm_filter_includes_boundaries(sample_tracks: list[dict]) -> None:
    """Фильтр BPM включает граничные значения min_bpm и max_bpm."""
    bpm_filter = create_bpm_filter(95, 135)
    result = bpm_filter(sample_tracks)
    assert len(result) == 3
    assert all(95 <= t["BPM"] <= 135 for t in result)


def test_factories_handle_empty_list() -> None:
    """Все фабрики корректно возвращают пустой список при пустом входе."""
    assert create_genre_filter("Рок")([]) == []
    assert create_duration_filter(180)([]) == []
    assert create_bpm_filter(80, 150)([]) == []


def test_factories_are_independent(sample_tracks: list[dict]) -> None:
    """Две фабрики с разными параметрами работают независимо друг от друга."""
    pop_filter = create_genre_filter("Поп")
    rock_filter = create_genre_filter("Рок")

    pop_tracks = pop_filter(sample_tracks)
    rock_tracks = rock_filter(sample_tracks)

    assert len(pop_tracks) == 2
    assert len(rock_tracks) == 1
    assert pop_tracks[0]["genre"] == "Поп"
    assert rock_tracks[0]["genre"] == "Рок"


def test_pipeline_applies_filters_sequentially(sample_tracks: list[dict]) -> None:
    """Конвейер create_pipeline последовательно применяет все фильтры."""
    pipeline = create_pipeline(
        [
            create_genre_filter("Поп"),
            create_duration_filter(190),
            create_bpm_filter(100, 130),
        ]
    )
    result = pipeline(sample_tracks)
    assert len(result) == 1
    assert result[0]["title"] == "T2"


def test_pipeline_empty_filters_returns_original(sample_tracks: list[dict]) -> None:
    """Пустой конвейер возвращает исходный список треков без изменений."""
    empty_pipeline = create_pipeline([])
    assert empty_pipeline(sample_tracks) == sample_tracks

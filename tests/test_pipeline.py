"""Модульные тесты для класса-конвейера MusicPipeline (pytest)."""

import pytest
from playlistcli.factories import (
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
)
from playlistcli.pipeline import MusicPipeline


@pytest.fixture
def pipeline_tracks() -> list[dict]:
    """Фикстура с тестовыми треками для конвейера."""
    return [
        {"title": "T1", "genre": "Рок", "BPM": 140, "duration": 190},
        {"title": "T2", "genre": "Рок", "BPM": 85, "duration": 250},
        {"title": "T3", "genre": "Поп", "BPM": 120, "duration": 180},
    ]


def test_pipeline_process_applies_filters_in_order(pipeline_tracks: list[dict]) -> None:
    """Метод process() последовательно применяет фильтры и не мутирует исходный список."""
    original_copy = list(pipeline_tracks)
    pipeline = MusicPipeline(
        [
            create_genre_filter("Рок"),
            create_duration_filter(200),
            create_bpm_filter(100, 150),
        ]
    )

    result = pipeline.process(pipeline_tracks)

    assert len(result) == 1
    assert result[0]["title"] == "T1"
    assert pipeline_tracks == original_copy


def test_pipeline_len_returns_filter_count() -> None:
    """Метод __len__ возвращает количество фильтров в конвейере."""
    pipeline = MusicPipeline([create_genre_filter("Рок"), create_duration_filter(200)])
    assert len(pipeline) == 2
    assert len(MusicPipeline([])) == 0


def test_pipeline_iter_yields_all_filters() -> None:
    """Метод __iter__ позволяет итерироваться по фильтрам конвейера."""
    f1 = create_genre_filter("Рок")
    f2 = create_bpm_filter(90, 130)
    pipeline = MusicPipeline([f1, f2])

    collected = list(pipeline)
    assert collected == [f1, f2]

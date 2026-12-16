"""Тесты граничных случаев и обработки исключений (pytest)."""

import json
from pathlib import Path
import pytest
from main import InvalidDataFormatError, load_data
from playlistcli.factories import create_duration_filter, create_genre_filter
from playlistcli.pipeline import MusicPipeline


def test_empty_input_data_in_pipeline() -> None:
    """Конвейер с фильтрами корректно обрабатывает пустой список треков без ошибок."""
    pipeline = MusicPipeline([create_genre_filter("Рок"), create_duration_filter(200)])
    assert pipeline.process([]) == []


def test_single_element_passes_and_fails_filter() -> None:
    """Корректная работа с минимальным набором данных (1 трек)."""
    single_track = [{"title": "Соло", "genre": "Рок", "BPM": 120, "duration": 180}]

    assert len(create_genre_filter("Рок")(single_track)) == 1
    assert create_genre_filter("Поп")(single_track) == []


def test_missing_key_in_track_dict() -> None:
    """Отсутствие ключа 'genre' безопасно обрабатывается через dict.get() без KeyError."""
    incomplete_tracks = [{"title": "Без жанра", "BPM": 120, "duration": 180}]
    assert create_genre_filter("Рок")(incomplete_tracks) == []


def test_missing_numeric_key_raises_type_error() -> None:
    """Отсутствие числового поля 'duration' вызывает TypeError при сравнении с int."""
    broken_tracks = [{"title": "Без длительности", "genre": "Рок", "BPM": 120}]
    duration_filter = create_duration_filter(200)

    with pytest.raises(TypeError):
        duration_filter(broken_tracks)


def test_load_data_raises_file_not_found(tmp_path: Path) -> None:
    """Функция load_data выбрасывает FileNotFoundError для несуществующего файла."""
    missing_file = tmp_path / "does_not_exist.json"

    with pytest.raises(FileNotFoundError, match="Файл не найден"):
        load_data(missing_file)


def test_load_data_raises_invalid_format_for_missing_keys(tmp_path: Path) -> None:
    """Функция load_data выбрасывает InvalidDataFormatError при нехватке обязательных полей."""
    bad_json = tmp_path / "bad.json"
    bad_json.write_text(json.dumps([{"title": "Только название"}]), encoding="utf-8")

    with pytest.raises(InvalidDataFormatError, match="отсутствуют обязательные поля"):
        load_data(bad_json)

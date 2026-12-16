"""Модульные тесты для класса-анализатора Playlist (pytest)."""

import pytest
from playlistcli.analyzers import Playlist
from playlistcli.factories import create_duration_filter, create_genre_filter


@pytest.fixture
def playlist_tracks() -> list[dict]:
    """Фикстура с набором из 4 треков для тестирования Playlist."""
    return [
        {"title": "T1", "genre": "Рок", "BPM": 120, "duration": 180},
        {"title": "T2", "genre": "Поп", "BPM": 110, "duration": 200},
        {"title": "T3", "genre": "Рок", "BPM": 130, "duration": 150},
        {"title": "T4", "genre": "Джаз", "BPM": 90, "duration": 240},
    ]


def test_playlist_len_returns_track_count(playlist_tracks: list[dict]) -> None:
    """Метод __len__ возвращает точное количество треков в плейлисте."""
    playlist = Playlist(playlist_tracks)
    assert len(playlist) == 4
    assert len(Playlist([])) == 0


def test_playlist_call_filters_and_updates_history(playlist_tracks: list[dict]) -> None:
    """Вызов экземпляра playlist(filter) фильтрует треки и записывает имя фильтра в историю."""
    playlist = Playlist(playlist_tracks)
    returned = playlist(create_genre_filter("Рок"))(create_duration_filter(170))

    assert returned is playlist
    assert len(playlist) == 1
    assert playlist.tracks[0]["title"] == "T3"
    assert playlist.history() == ["music_genre", "music_duration"]


def test_playlist_str_empty() -> None:
    """Метод __str__ возвращает корректное сообщение для пустого плейлиста."""
    playlist = Playlist([])
    assert str(playlist) == "Плейлист пуст"


def test_playlist_str_truncates_after_three_tracks(playlist_tracks: list[dict]) -> None:
    """Метод __str__ выводит только первые 3 трека и многоточие, если треков больше."""
    playlist = Playlist(playlist_tracks)
    output = str(playlist)

    assert "Плейлист:" in output
    assert "T1 (Рок, 120 BPM, 180 сек)" in output
    assert "T3 (Рок, 130 BPM, 150 сек)" in output
    assert "T4" not in output
    assert output.endswith("...")


def test_playlist_tracks_and_history_return_copies(playlist_tracks: list[dict]) -> None:
    """Свойство tracks и метод history() возвращают копии внутренних списков."""
    playlist = Playlist(playlist_tracks)
    playlist(create_genre_filter("Рок"))

    tracks_copy = playlist.tracks
    tracks_copy.clear()
    history_copy = playlist.history()
    history_copy.clear()

    assert len(playlist) == 2
    assert playlist.history() == ["music_genre"]

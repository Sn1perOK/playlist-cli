"""Класс-анализатор плейлиста"""

from typing import Any, Callable

Track = dict[str, Any]
TrackFilter = Callable[[list[Track]], list[Track]]

class Playlist:
    """Хранит список треков, применяет фильтры и ведёт историю изменений"""

    def __init__(self, tracks: list[Track]) -> None:
        self._tracks: list[Track] = list(tracks)
        self._history: list[str] = []

    @property
    def tracks(self) -> list[Track]:
        """Возвращает копию текущего списка треков"""
        return list(self._tracks)

    def __call__(self, transformer: TrackFilter) -> "Playlist":
        """Применяет фильтр к трекам и записывает его имя в историю"""
        self._tracks = transformer(self._tracks)
        self._history.append(transformer.__name__)
        return self

    def __len__(self) -> int:
        """Возвращает количество треков в плейлисте"""
        return len(self._tracks)

    def __str__(self) -> str:
        """Возвращает строковое представление первых трёх треков плейлиста"""
        if len(self._tracks) == 0:
            return "Плейлист пуст"

        result = f"Плейлист:\n"
        for track in self._tracks[:3]:
            result += f"- {track['title']} ({track['genre']}, {track['BPM']} BPM, {track['duration']} сек)\n"
        if len(self._tracks) > 3:
            result += "..."
        return result.strip()

    def history(self) -> list[str]:
        """Возвращает список имён применённых фильтров"""
        return list(self._history)
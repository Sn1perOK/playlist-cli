"""Тесты для фабрик фильтров."""

import unittest
from playlistcli.factories import (
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
    create_pipeline,
)


class TestFactories(unittest.TestCase):
    def setUp(self) -> None:
        self.tracks = [
            {"title": "T1", "genre": "Рок", "BPM": 135, "duration": 210},
            {"title": "T2", "genre": "Поп", "BPM": 120, "duration": 185},
            {"title": "T3", "genre": "Техно", "BPM": 95, "duration": 160},
        ]

    def test_genre_filter(self) -> None:
        rock = create_genre_filter("Рок")(self.tracks)
        self.assertEqual(len(rock), 1)
        self.assertEqual(rock[0]["title"], "T1")

    def test_duration_and_bpm_filters(self) -> None:
        short = create_duration_filter(190)(self.tracks)
        self.assertEqual(len(short), 2)
        bpm = create_bpm_filter(110, 140)(self.tracks)
        self.assertEqual(len(bpm), 2)

    def test_functional_pipeline_empty(self) -> None:
        pipe = create_pipeline([create_genre_filter("Рок"), create_duration_filter(150)])
        self.assertEqual(pipe(self.tracks), [])

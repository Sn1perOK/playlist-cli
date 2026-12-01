"""Тесты для класса MusicPipeline."""

import unittest
from playlistcli.factories import create_duration_filter, create_genre_filter
from playlistcli.pipeline import MusicPipeline


class TestMusicPipeline(unittest.TestCase):
    def test_pipeline_process_and_iter(self) -> None:
        tracks = [
            {"title": "T1", "genre": "Техно", "BPM": 95, "duration": 160},
            {"title": "T2", "genre": "Техно", "BPM": 100, "duration": 150},
        ]
        pipe = MusicPipeline([create_genre_filter("Техно"), create_duration_filter(155)])
        self.assertEqual(len(pipe), 2)
        self.assertEqual(len(list(pipe)), 2)
        res = pipe.process(tracks)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["title"], "T2")

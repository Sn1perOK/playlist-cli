"""Тесты для класса Playlist."""

import unittest
from playlistcli.analyzers import Playlist
from playlistcli.factories import create_genre_filter


class TestPlaylist(unittest.TestCase):
    def test_playlist_call_and_history(self) -> None:
        tracks = [
            {"title": "T1", "genre": "Рок", "BPM": 135, "duration": 210},
            {"title": "T2", "genre": "Поп", "BPM": 120, "duration": 185},
        ]
        pl = Playlist(tracks)
        self.assertEqual(len(pl), 2)
        pl(create_genre_filter("Поп"))
        self.assertEqual(len(pl), 1)
        self.assertEqual(pl.history(), ["music_genre"])
        self.assertIn("T2", str(pl))

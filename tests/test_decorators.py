"""Тесты для декораторов."""

import unittest
from playlistcli.decorators import count_calls, retry


class TestDecorators(unittest.TestCase):
    def test_count_calls(self) -> None:
        @count_calls
        def add(a: int, b: int) -> int:
            return a + b

        self.assertEqual(add(2, 3), 5)
        self.assertEqual(add(1, 1), 2)
        self.assertEqual(add.call_count, 2)  # type: ignore[attr-defined]

    def test_retry_succeeds_after_failure(self) -> None:
        attempts = {"count": 0}

        @retry(times=3)
        def flaky() -> str:
            attempts["count"] += 1
            if attempts["count"] < 2:
                raise ValueError("fail")
            return "ok"

        self.assertEqual(flaky(), "ok")
        self.assertEqual(attempts["count"], 2)

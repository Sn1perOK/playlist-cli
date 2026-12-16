"""Модульные тесты для декораторов (pytest)."""

import logging
import pytest
from playlistcli.decorators import count_calls, log_calls, retry


def test_log_calls_logs_and_returns_result(caplog: pytest.LogCaptureFixture) -> None:
    """Декоратор @log_calls записывает вызов и результат в лог и возвращает значение."""

    @log_calls
    def add_numbers(a: int, b: int) -> int:
        return a + b

    with caplog.at_level(logging.DEBUG, logger="playlistcli"):
        result = add_numbers(2, 3)

    assert result == 5
    assert "Вызов add_numbers с аргументами: (2, 3)" in caplog.text
    assert "Результат add_numbers: 5" in caplog.text


def test_count_calls_increments_and_is_independent() -> None:
    """Декоратор @count_calls считает вызовы отдельно для каждой функции."""

    @count_calls
    def first_func(x: int) -> int:
        return x * 2

    @count_calls
    def second_func(x: int) -> int:
        return x + 1

    assert first_func.call_count == 0
    assert second_func.call_count == 0

    first_func(5)
    first_func(10)
    second_func(7)

    assert first_func.call_count == 2
    assert second_func.call_count == 1


def test_retry_succeeds_after_failures() -> None:
    """Декоратор @retry успешно завершает вызов, если функция сработала в пределах попыток."""
    attempts = 0

    @retry(times=3)
    def unstable_operation() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise ConnectionError("Временный сбой")
        return "Успешно"

    assert unstable_operation() == "Успешно"
    assert attempts == 3


def test_retry_raises_after_all_attempts_fail() -> None:
    """Декоратор @retry пробрасывает последнее исключение, если все попытки исчерпаны."""
    attempts = 0

    @retry(times=2)
    def always_failing() -> None:
        nonlocal attempts
        attempts += 1
        raise RuntimeError("Критическая ошибка")

    with pytest.raises(RuntimeError, match="Критическая ошибка"):
        always_failing()

    assert attempts == 2


def test_decorators_preserve_metadata_with_wraps() -> None:
    """Декораторы сохраняют __name__ и __doc__ исходной функции (functools.wraps)."""

    @log_calls
    @count_calls
    @retry(times=2)
    def sample_function() -> None:
        """Документация тестовой функции."""

    assert sample_function.__name__ == "sample_function"
    assert sample_function.__doc__ == "Документация тестовой функции."

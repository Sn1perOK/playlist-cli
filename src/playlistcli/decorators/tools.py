"""Вспомогательные декораторы для логирования, подсчёта вызовов и повторов"""

import functools
import logging
from typing import Any, Callable

logger = logging.getLogger("playlistcli")

def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Декоратор для записи в лог имени функции, аргументов и результата"""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        result = func(*args, **kwargs)
        logger.debug(f"Вызов {func.__name__} с аргументами: {args}")
        logger.debug(f"Результат {func.__name__}: {result}")
        return result

    return wrapper

def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Декоратор для подсчёта количества вызовов функции"""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1
        return func(*args, **kwargs)

    wrapper.call_count = 0
    return wrapper

def retry(times: int = 3) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Декоратор для повторного вызова функции при возникновении исключения"""

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception = None
            for _ in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
            if last_exception is not None:
                raise last_exception

        return wrapper

    return decorator
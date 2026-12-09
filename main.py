"""Точка входа CLI-утилиты для фильтрации и анализа плейлистов."""

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any

SRC_PATH = Path(__file__).resolve().parent / "src"
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

from playlistcli import MusicPipeline, Playlist, __version__, setup_logging
from playlistcli.decorators import log_calls
from playlistcli.factories import (
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
)

LOG_PATH = Path("data") / "app.log"
Track = dict[str, Any]
logger = logging.getLogger("playlistcli")


class InvalidDataFormatError(ValueError):
    """Исключение при неверной структуре JSON-данных."""


def load_data(file_path: Path) -> list[Track]:
    """Читает и валидирует JSON-файл со списком треков."""
    if not file_path.exists():
        raise FileNotFoundError(f"Файл не найден: {file_path}")
    if file_path.is_dir():
        raise IsADirectoryError(f"Указанный путь является директорией, а не файлом: {file_path}")

    raw_text = file_path.read_text(encoding="utf-8")
    if not raw_text.strip():
        logger.warning(f"Файл {file_path} пуст. Работа продолжается с пустым списком.")
        return []

    data = json.loads(raw_text)
    if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
        raise InvalidDataFormatError("Ожидался JSON-массив объектов (треков).")

    required_keys = {"title", "genre", "BPM", "duration"}
    for idx, track in enumerate(data):
        if not required_keys.issubset(track.keys()):
            raise InvalidDataFormatError(
                f"В элементе #{idx} отсутствуют обязательные поля {required_keys}."
            )

    return data


def save_data(file_path: Path, data: list[Track]) -> None:
    """Сохраняет список треков в JSON-файл, создавая при необходимости директории."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(data, ensure_ascii=False, indent=2)
    file_path.write_text(serialized, encoding="utf-8")


def build_filters(args: argparse.Namespace) -> list[Any]:
    """Собирает список фильтров на основе переданных аргументов CLI."""
    filters = []
    if args.genre is not None:
        f = create_genre_filter(args.genre)
        filters.append(log_calls(f) if args.verbose else f)

    if args.max_seconds is not None:
        f = create_duration_filter(args.max_seconds)
        filters.append(log_calls(f) if args.verbose else f)

    if args.bpm_range is not None:
        min_bpm, max_bpm = args.bpm_range
        f = create_bpm_filter(min_bpm, max_bpm)
        filters.append(log_calls(f) if args.verbose else f)

    return filters


def mode_process(data: list[Track], args: argparse.Namespace) -> list[Track]:
    """Режим конвейерной обработки треков."""
    filters = build_filters(args)
    if not filters:
        logger.warning("Фильтры не заданы — возвращаются исходные данные.")
        return data

    pipeline = MusicPipeline(filters)
    current = pipeline.process(data)
    logger.info(f"Конвейер завершён, осталось треков: {len(current)}")

    return current


def mode_analyze(data: list[Track], args: argparse.Namespace) -> list[Track]:
    """Режим анализа плейлиста с ведением истории операций."""
    playlist = Playlist(data)
    filters = build_filters(args)

    if not filters:
        logger.warning("Фильтры не заданы — анализ исходного плейлиста.")
    else:
        for filter_func in filters:
            playlist(filter_func)
            logger.info(f"Анализатор применил '{filter_func.__name__}', треков: {len(playlist)}")

    print(playlist)
    print(f"Всего треков после анализа: {len(playlist)}")
    print(f"История применённых фильтров: {playlist.history()}")
    return playlist.tracks


def mode_stats(data: list[Track]) -> None:
    """Режим вывода сводной статистики по плейлисту."""
    playlist = Playlist(data)
    total = len(playlist)
    print("=== Статистика плейлиста ===")
    print(f"Количество треков: {total}")

    if total == 0:
        logger.info("Статистика запрошена для пустого плейлиста")
        return

    genres = sorted({track["genre"] for track in data})
    bpms = [track["BPM"] for track in data]
    durations = [track["duration"] for track in data]
    avg_duration = sum(durations) / total

    print(f"Уникальные жанры ({len(genres)}): {', '.join(genres)}")
    print(f"Диапазон BPM: {min(bpms)} – {max(bpms)}")
    print(f"Средняя длительность трека: {avg_duration:.1f} сек.")
    print(f"Общая длительность плейлиста: {sum(durations)} сек.")
    logger.info(f"Выведена статистика для {total} треков")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="playlist-cli",
        description="CLI-утилита для фильтрации и анализа музыкальных плейлистов (ЛР №10, Closure_5).",
        epilog=(
            "Примеры использования:\n"
            "  python main.py -i data/input.json --mode process --genre Поп -v\n"
            "  python main.py -i data/input.json --mode analyze --max-seconds 200 --bpm-range 100 140\n"
            "  python main.py -i data/input.json --mode stats"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("-i", "--input", required=True, type=str, help="Путь к входному JSON-файлу с треками (обязательный).")
    parser.add_argument("-o", "--output", default="data/output.json", type=str, help="Путь к выходному JSON-файлу (по умолчанию: data/output.json).")
    parser.add_argument("-m", "--mode", choices=["process", "analyze", "stats"], default="process", help="Режим работы утилиты: process, analyze или stats (по умолчанию: process).")
    parser.add_argument("-v", "--verbose", action="store_true", help="Включить подробный вывод шагов выполнения.")
    parser.add_argument("--genre", type=str, default=None, help="Фильтр по жанру трека (например: Рок, Поп, Техно).")
    parser.add_argument("--max-seconds", type=int, default=None, help="Максимальная длительность трека в секундах (целое число).")
    parser.add_argument("--bpm-range", nargs=2, type=int, metavar=("MIN_BPM", "MAX_BPM"), default=None, help="Диапазон темпа BPM: два целых числа (минимум и максимум).")
    return parser.parse_args()


def main() -> int:
    """Главная функция приложения. Возвращает код выхода ОС."""
    args = parse_args()
    setup_logging(LOG_PATH, verbose=args.verbose)

    logger.info(f"Запуск playlist-cli v{__version__}")
    logger.debug(f"Аргументы запуска: {vars(args)}")

    input_path = Path(args.input)
    output_path = Path(args.output)

    try:
        tracks = load_data(input_path)
        logger.info(f"Загружен файл: {input_path} ({len(tracks)} треков)")
    except FileNotFoundError as exc:
        logger.error(str(exc))
        return 1
    except IsADirectoryError as exc:
        logger.error(str(exc))
        return 1
    except PermissionError:
        logger.error(f"Нет прав на чтение файла: {input_path}")
        return 1
    except (json.JSONDecodeError, UnicodeDecodeError, InvalidDataFormatError) as exc:
        logger.error(f"Некорректный формат данных в файле {input_path}: {exc}")
        return 3

    if args.mode == "stats":
        mode_stats(tracks)
        logger.info("Успешное завершение работы (режим stats)")
        return 0

    if args.mode == "process":
        result_tracks = mode_process(tracks, args)
    else:
        result_tracks = mode_analyze(tracks, args)

    try:
        save_data(output_path, result_tracks)
        logger.info(f"Результат сохранён в {output_path} ({len(result_tracks)} треков)")
        print(f"Готово! Сохранено треков: {len(result_tracks)} -> {output_path}")
    except PermissionError:
        logger.error(f"Нет прав на запись в файл: {output_path}")
        return 2
    except OSError as exc:
        logger.error(f"Ошибка ввода-вывода при сохранении {output_path}: {exc}")
        return 2

    logger.info("Успешное завершение работы")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Точка входа CLI-утилиты для фильтрации и анализа плейлистов."""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

# Добавляем src в sys.path для корректного абсолютного импорта из корня проекта
SRC_PATH = Path(__file__).resolve().parent / "src"
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

from playlistcli import MusicPipeline ,Playlist, __version__
from playlistcli.decorators import log_calls
from playlistcli.factories import (
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
)

LOG_PATH = Path("data") / "app.log"
Track = dict[str, Any]


def write_log(level: str, message: str) -> None:
    """Записывает сообщение с временной меткой в файл журнала data/app.log."""
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{timestamp}] [{level}] {message}\n"
        with LOG_PATH.open("a", encoding="utf-8") as log_file:
            log_file.write(line)
    except OSError as exc:
        print(f"Предупреждение: не удалось записать в лог ({exc})", file=sys.stderr)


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
        print(f"Предупреждение: файл {file_path} пуст. Работа продолжается с пустым списком.")
        write_log("WARNING", f"Файл пустой: {file_path}")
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
        print("Предупреждение: фильтры не заданы — возвращаются исходные данные.")
        write_log("WARNING", "Фильтры не заданы, данные возвращены без изменений")
        return data

    pipeline = MusicPipeline(filters)
    current = list(data)
    for filter_func in pipeline:
        current = filter_func(current)
        write_log(
            "INFO",
            f"Применён фильтр '{filter_func.__name__}', осталось треков: {len(current)}",
        )
        if args.verbose:
            print(f"[VERBOSE] После '{filter_func.__name__}': {len(current)} трек(ов)")

    return current


def mode_analyze(data: list[Track], args: argparse.Namespace) -> list[Track]:
    """Режим анализа плейлиста с ведением истории операций."""
    playlist = Playlist(data)
    filters = build_filters(args)

    if not filters:
        print("Предупреждение: фильтры не заданы — анализ исходного плейлиста.")
        write_log("WARNING", "В режиме analyze фильтры не заданы")
    else:
        for filter_func in filters:
            playlist(filter_func)
            write_log(
                "INFO",
                f"Анализатор применил '{filter_func.__name__}', треков: {len(playlist)}",
            )

    print(playlist)
    print(f"Всего треков после анализа: {len(playlist)}")
    print(f"История применённых фильтров: {playlist.history()}")
    return playlist.tracks


def mode_stats(data: list[Track]) -> None:
    """Режим вывода сводной статистики по плейлисту."""
    playlist = Playlist(data)
    total = len(playlist)
    print(f"=== Статистика плейлиста ===")
    print(f"Количество треков: {total}")

    if total == 0:
        write_log("INFO", "Статистика запрошена для пустого плейлиста")
        return

    genres = sorted({track["genre"] for track in data})
    bpms = [track["BPM"] for track in data]
    durations = [track["duration"] for track in data]
    avg_duration = sum(durations) / total

    print(f"Уникальные жанры ({len(genres)}): {', '.join(genres)}")
    print(f"Диапазон BPM: {min(bpms)} – {max(bpms)}")
    print(f"Средняя длительность трека: {avg_duration:.1f} сек.")
    print(f"Общая длительность плейлиста: {sum(durations)} сек.")
    write_log("INFO", f"Выведена статистика для {total} треков")


def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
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
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        type=str,
        help="Путь к входному JSON-файлу с треками (обязательный).",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="data/output.json",
        type=str,
        help="Путь к выходному JSON-файлу (по умолчанию: data/output.json).",
    )
    parser.add_argument(
        "-m",
        "--mode",
        choices=["process", "analyze", "stats"],
        default="process",
        help="Режим работы утилиты: process, analyze или stats (по умолчанию: process).",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Включить подробный вывод шагов выполнения.",
    )
    parser.add_argument(
        "--genre",
        type=str,
        default=None,
        help="Фильтр по жанру трека (например: Рок, Поп, Техно).",
    )
    parser.add_argument(
        "--max-seconds",
        type=int,
        default=None,
        help="Максимальная длительность трека в секундах (целое число).",
    )
    parser.add_argument(
        "--bpm-range",
        nargs=2,
        type=int,
        metavar=("MIN_BPM", "MAX_BPM"),
        default=None,
        help="Диапазон темпа BPM: два целых числа (минимум и максимум).",
    )
    return parser.parse_args()


def main() -> int:
    """Главная функция приложения. Возвращает код выхода ОС."""
    args = parse_args()
    write_log("INFO", f"Запуск playlist-cli v{__version__}")
    write_log("INFO", f"Аргументы: {vars(args)}")

    input_path = Path(args.input)
    output_path = Path(args.output)

    try:
        tracks = load_data(input_path)
        write_log("INFO", f"Загружен файл: {input_path} ({len(tracks)} треков)")
    except FileNotFoundError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 1
    except IsADirectoryError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 1
    except PermissionError:
        msg = f"Нет прав на чтение файла: {input_path}"
        print(f"Ошибка: {msg}", file=sys.stderr)
        write_log("ERROR", msg)
        return 1
    except (json.JSONDecodeError, UnicodeDecodeError, InvalidDataFormatError) as exc:
        msg = f"Некорректный формат данных в файле {input_path}: {exc}"
        print(f"Ошибка: {msg}", file=sys.stderr)
        write_log("ERROR", msg)
        return 3

    if args.mode == "stats":
        mode_stats(tracks)
        write_log("INFO", "Успешное завершение работы (режим stats)")
        return 0

    if args.mode == "process":
        result_tracks = mode_process(tracks, args)
    else:
        result_tracks = mode_analyze(tracks, args)

    try:
        save_data(output_path, result_tracks)
        write_log("INFO", f"Результат сохранён в {output_path} ({len(result_tracks)} треков)")
        print(f"Готово! Сохранено треков: {len(result_tracks)} -> {output_path}")
    except PermissionError:
        msg = f"Нет прав на запись в файл: {output_path}"
        print(f"Ошибка: {msg}", file=sys.stderr)
        write_log("ERROR", msg)
        return 2
    except OSError as exc:
        msg = f"Ошибка ввода-вывода при сохранении {output_path}: {exc}"
        print(f"Ошибка: {msg}", file=sys.stderr)
        write_log("ERROR", msg)
        return 2

    write_log("INFO", "Успешное завершение работы")
    return 0


if __name__ == "__main__":
    sys.exit(main())

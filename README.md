# playlist-cli

Консольная утилита (CLI) для фильтрации, конвейерной обработки и статистического анализа музыкальных плейлистов. Разработана на базе модульного рефакторинга лабораторной работы № 8.

**Репозиторий на GitHub:** [https://github.com](https://github.com/Sn1perOK/playlist-cli)

---

## 1. Вариант и предметная область
* **Л.Р. № 8:** Closure_5 (Вариант 5)
* **Предметная область:** Музыкальные треки и плейлисты
* **Режимы работы:**
  * `process` — последовательная фильтрация треков через конвейер `MusicPipeline` с сохранением результата в файл.
  * `analyze` — интерактивная фильтрация через класс-анализатор `Playlist` с выводом первых треков и истории применённых фильтров.
  * `stats` — вывод сводной статистики по плейлисту (количество треков, уникальные жанры, диапазон BPM, средняя и общая длительность).

## 2. Обоснование формата входных данных
Для хранения входных данных выбран формат **.json**, так как каждый трек представляет собой структурированную запись с несколькими разнотипными полями (**title**, **genre**, **BPM**, **duration**).

## 3. Структура проекта

```text
playlist-cli/
├── README.md               # Документация и отчёт по работе
├── REPORT_DEBUGGING.md     # Отчёт об отладке (ЛР №11)
├── REPORT_PROFILING.md     # Отчёт о профилировании (ЛР №11)
├── LICENSE                 # Лицензия MIT
├── requirements.txt        # Зависимости проекта (только Python 3.12)
├── .gitignore              # Исключения Git
├── main.py                 # Точка входа CLI-утилиты
├── data/
│   ├── input.json          # Входные данные плейлиста
│   ├── output.json         # Результат работы (игнорируется Git)
│   └── app.log             # Журнал работы утилиты (игнорируется Git)
├── src/
│   └── playlistcli/
│       ├── __init__.py     # Версия и публичный API пакета
│       ├── logger.py       # Настройка логирования (ЛР №11)
│       ├── factories/      # Фабрики-замыкания фильтров (Задание 1 ЛР №8)
│       ├── decorators/     # Декораторы log_calls, count_calls, retry (Задание 2 ЛР №8)
│       ├── analyzers/      # Класс-анализатор Playlist (Задание 3 ЛР №8)
│       └── pipeline/       # Класс-конвейер MusicPipeline (Задание 4 ЛР №8)
├── tests/                  # Дымовые тесты unittest и отладочный скрипт
└── examples/
    └── demo_usage.sh       # Примеры запуска утилиты

```

## 4. Установка и требования
* **Требования:** Python **3.10** или выше.
* **Внешние зависимости:** не требуются (используется только стандартная библиотека Python: **argparse**, **json**, **pathlib**, **datetime**, **unittest**, **functools**, **typing**).

Клонирование и переход в директорию проекта:
```bash
git clone https://github.com/Sn1perOK/playlist-cli
cd playlist-cli
```

## 5. Формат входного файла
Входной файл (`data/input.json`) должен представлять собой JSON-массив объектов со следующими полями:

```json
[
  {"title": "Где-то но не тут", "genre": "Рок", "BPM": 135, "duration": 210},
  {"title": "Космический дракон", "genre": "Поп", "BPM": 120, "duration": 185},
  {"title": "Рисунки", "genre": "Техно", "BPM": 95, "duration": 160}
]
```

## 6. Аргументы командной строки (CLI)

| Аргумент | Короткий | Тип | Обязательный | По умолчанию | Описание |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `--input` | `-i` | `str` | Да | — | Путь к входному JSON-файлу с треками |
| `--output` | `-o` | `str` | Нет | `data/output.json` | Путь для сохранения отфильтрованного результата |
| `--mode` | `-m` | `str` | Нет | `process` | Режим работы: `process`, `analyze` или `stats` |
| `--verbose` | `-v` | флаг | Нет | `False` | Включить подробный вывод шагов и декоратор `@log_calls` |
| `--genre` | — | `str` | Нет | `None` | Фильтр по жанру трека (например: `Рок`, `Поп`, `Техно`) |
| `--max-seconds` | — | `int` | Нет | `None` | Максимальная длительность трека в секундах |
| `--bpm-range` | — | `int int` | Нет | `None` | Диапазон темпа BPM (два целых числа: `MIN_BPM MAX_BPM`) |
| `--help` | `-h` | флаг | Нет | — | Вывести справочное сообщение и выйти |

## 7. Примеры запуска

1. **Просмотр справки:**
   ```bash
   python main.py --help
   ```

2. **Конвейерная фильтрация с подробным выводом (`process`):**
   ```bash
   python main.py -i data/input.json -o data/output.json --mode process --genre Поп --max-seconds 200 -v
   ```

3. **Анализ плейлиста с фильтрацией по диапазону BPM (`analyze`):**
   ```bash
   python main.py -i data/input.json --mode analyze --bpm-range 95 135
   ```

4. **Получение сводной статистики по плейлисту (`stats`):**
   ```bash
   python main.py -i data/input.json --mode stats
   ```

5. **Запуск без фильтров (выводит предупреждение и сохраняет исходные данные):**
   ```bash
   python main.py -i data/input.json --mode process
   ```

## 8. Тестирование и покрытие кода
В проекте используется фреймворк `pytest` (29 модульных тестов) и инструмент анализа покрытия `coverage.py`.

**Запуск всех тестов:**
```bash
pytest tests/ -v
```
**Замер покрытия кода:**
```bash
coverage run --source=src -m pytest tests/ -v
coverage report
```

Текущее покрытие пакета `src/playlistcli/` составляет 89%.

---

## 9. Отчёт о проверке и тестировании

### История коммитов и ветвления (`git log --graph --oneline --all`)
```text
*   9d04c0d (HEAD -> main) merge: интеграция утилиты командной строки и образцов данных
|\  
| * 4a9503d (feature/cli) chore: добавление примера входного набора данных и демонстрационного скрипта использования
| * a6f8702 feat: реализация операций ввода-вывода файлов с использованием pathlib и обработкой ошибок
| * 326d935 feat: добавлен интерфейс командной строки с использованием argparse
|/  
*   fb9671e merge: интеграция модульного пакета и дымовых тестов
|\  
| * ad500f1 (feature/refactoring) test: добавлены дымовые тесты для фабрик, декораторов, анализатора и конвейера
| * b44ced0 refactor: разделение кода ЛР8 на модульный пакет playlistcli
|/  
* 5e8c147 chore: инициализация проекта, добавление gitignore и лицензии

```

### Результаты запуска тестов (`python -m unittest discover -s tests -t . -v`)
```text
test_empty_playlist_str (tests.test_analyzers.TestPlaylist.test_empty_playlist_str) ... ok
test_playlist_call_and_history (tests.test_analyzers.TestPlaylist.test_playlist_call_and_history) ... ok
test_playlist_str_truncates_after_three (tests.test_analyzers.TestPlaylist.test_playlist_str_truncates_after_three) ... ok
test_count_calls (tests.test_decorators.TestDecorators.test_count_calls) ... ok
test_retry_succeeds_after_failure (tests.test_decorators.TestDecorators.test_retry_succeeds_after_failure) ... ok
test_duration_and_bpm_filters (tests.test_factories.TestFactories.test_duration_and_bpm_filters) ... ok
test_functional_pipeline_empty (tests.test_factories.TestFactories.test_functional_pipeline_empty) ... ok
test_genre_filter (tests.test_factories.TestFactories.test_genre_filter) ... ok
test_pipeline_process_and_iter (tests.test_pipeline.TestMusicPipeline.test_pipeline_process_and_iter) ... ok

----------------------------------------------------------------------
Ran 9 tests in 0.000s

OK

Process finished with exit code 0
```

### Проверка негативных сценариев и кодов возврата
* **Входной файл не существует** (`python main.py -i missing.json`) → сообщение об ошибке, код выхода: 
```text
Ошибка: Файл не найден: missing.json

Process finished with exit code 1
```
* **Передана директория вместо файла** (`python main.py -i data/`) → сообщение об ошибке, код выхода
```text
Ошибка: Указанный путь является директорией, а не файлом: data

Process finished with exit code 1
```
* **Пустой входной файл** (`python main.py -i data/empty.json`) → предупреждение, продолжение работы с пустым списком, код выхода 
```text
Предупреждение: файл data\empty.json пуст. Работа продолжается с пустым списком.
Предупреждение: фильтры не заданы — возвращаются исходные данные.
Готово! Сохранено треков: 0 -> data\output.json

Process finished with exit code 0
```
* **Некорректный JSON / неверная структура** (`python main.py -i data/broken.json`) → сообщение об ошибке формата, код выхода
```text
Ошибка: Некорректный формат данных в файле data\broken.json: Expecting property name enclosed in double quotes: line 1 column 3 (char 2)

Process finished with exit code 3
```
* **Нет прав на запись выходного файла** → сообщение об ошибке записи, код выхода **`2`**.

### Пример журнала работы (`data/app.log`)
```text
[2026-12-02 05:40:12] [INFO] Запуск playlist-cli v1.0.0
[2026-12-02 05:40:12] [INFO] Аргументы: {'input': 'missing.json', 'output': 'data/output.json', 'mode': 'process', 'verbose': False, 'genre': None, 'max_seconds': None, 'bpm_range': None}
[2026-12-02 05:40:12] [ERROR] Файл не найден: missing.json
[2026-12-02 05:42:29] [INFO] Запуск playlist-cli v1.0.0
[2026-12-02 05:42:29] [INFO] Аргументы: {'input': 'data/', 'output': 'data/output.json', 'mode': 'process', 'verbose': False, 'genre': None, 'max_seconds': None, 'bpm_range': None}
[2026-12-02 05:42:29] [ERROR] Указанный путь является директорией, а не файлом: data
[2026-12-02 05:43:16] [INFO] Запуск playlist-cli v1.0.0
[2026-12-02 05:43:16] [INFO] Аргументы: {'input': 'data/empty.json', 'output': 'data/output.json', 'mode': 'process', 'verbose': False, 'genre': None, 'max_seconds': None, 'bpm_range': None}
[2026-12-02 05:43:16] [ERROR] Файл не найден: data\empty.json
[2026-12-02 05:43:36] [INFO] Запуск playlist-cli v1.0.0
[2026-12-02 05:43:36] [INFO] Аргументы: {'input': 'data/broken.json', 'output': 'data/output.json', 'mode': 'process', 'verbose': False, 'genre': None, 'max_seconds': None, 'bpm_range': None}
[2026-12-02 05:43:36] [ERROR] Файл не найден: data\broken.json
```

---

## 10. Логирование

В проекте настроено структурированное логирование через стандартный модуль `logging` (`src/playlistcli/logger.py`). События записываются одновременно в консоль и в файл `data/app.log` в режиме дозаписи (`mode="a"`).

**Формат записи:**
`[YYYY-MM-DD HH:MM:SS] [LEVEL] Сообщение`

**Уровни логирования:**
* `DEBUG` — отладочная информация: аргументы запуска CLI, шаги конвейера `MusicPipeline` и вызовы функций с декоратором `@log_calls`.
* `INFO` — основные этапы выполнения программы (старт, загрузка и сохранение файлов, итоги фильтрации).
* `WARNING` — некритичные предупреждения (пустой входной файл или запуск без фильтров).
* `ERROR` — ошибки чтения/записи файлов, прав доступа или неверного формата JSON.

**Управление уровнем вывода:**
* Без флага `-v` в консоль выводятся сообщения уровня `INFO` и выше (`INFO`, `WARNING`, `ERROR`).
* С флагом `-v` (`--verbose`) в консоль выводятся все сообщения, включая `DEBUG`.
* В файл `data/app.log` всегда записываются все события начиная с `DEBUG`.

---

## 11. Отладка

Для поиска ошибок используется встроенный отладчик PyCharm с точками останова (breakpoints) без применения `print()`.

**Как запустить отладку в PyCharm:**
1. Кликните на поле слева от номера нужной строки, чтобы поставить красную точку останова (breakpoint).
2. Запустите скрипт в режиме отладки нажатием **`Shift + F9`** (или через иконку жука).
3. Используйте **`F8` (Step Over)** для пошагового выполнения и вкладку **Variables** для просмотра значений переменных.

Полный отчёт о найденных и исправленных ошибках в скрипте варианта `Closure_5` находится в файле [`REPORT_DEBUGGING.md`](REPORT_DEBUGGING.md).

---

## 12. Профилирование

Для поиска узких мест и замера скорости выполнения используются модули `cProfile` и `timeit`.

**Команда профилирования через `cProfile`:**
```bash
python -m cProfile -s cumulative main.py -i data/input.json --mode process --genre Поп --max-seconds 250
```

**Команда микробенчмаркинга через `timeit`:**
```bash
python -c "import timeit, json; from pathlib import Path; from src.playlistcli.factories import create_genre_filter, create_bpm_filter; data = json.loads(Path('data/input.json').read_text(encoding='utf-8')); print('genre_filter:', round(timeit.timeit(lambda: create_genre_filter('Поп')(data), number=1000), 5), 'сек')"
```

---

## 13. Автор
* **Студент:** *Ибрагимов Александр*
* **Группа:** *ИТ-2*

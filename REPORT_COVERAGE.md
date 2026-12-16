# Отчёт о тестировании и покрытии кода (ЛР №12)

**Проект:** `playlist-cli` (вариант `Closure_5`)  
**Инструменты:** `pytest 9.2.0`, `coverage.py`  
**Итоговое покрытие:** **89%** (требование: $\ge 70\%$)  
**Количество тестов:** **29 passed** (требование: $\ge 17$)

---

## 1. Результаты запуска тестов (`pytest`)

Команда запуска:
`coverage run --source=src -m pytest tests/ -v`

* Собрано и успешно выполнено тестов: **29 из 29 (100% PASSED)** за `0.21s`.
* Использованы фикстуры (`@pytest.fixture`), параметризация (`@pytest.mark.parametrize`), перехват логов (`caplog`), временные директории (`tmp_path`) и проверка исключений (`pytest.raises`).

---

## 2. Таблица покрытия кода (`coverage report`)

| Модуль | Всего строк (`Stmts`) | Пропущено (`Miss`) | Покрытие (`Cover`) |
|---|---|---|---|
| `src\playlistcli\__init__.py` | 5 | 0 | **100%** |
| `src\playlistcli\analyzers\__init__.py` | 2 | 0 | **100%** |
| `src\playlistcli\analyzers\playlist.py` | 27 | 0 | **100%** |
| `src\playlistcli\decorators\__init__.py` | 2 | 0 | **100%** |
| `src\playlistcli\decorators\tools.py` | 33 | 0 | **100%** |
| `src\playlistcli\factories\__init__.py` | 2 | 0 | **100%** |
| `src\playlistcli\factories\filters.py` | 22 | 0 | **100%** |
| `src\playlistcli\logger.py` | 17 | 14 | **18%** |
| `src\playlistcli\pipeline\__init__.py` | 2 | 0 | **100%** |
| `src\playlistcli\pipeline\processor.py` | 20 | 0 | **100%** |
| **TOTAL** | **132** | **14** | **89%** |

---

## 3. Анализ непокрытых строк и план улучшения

* **Что не покрыто:** 14 строк внутри функции `setup_logging()` в файле `src\playlistcli\logger.py` (строки инициализации `StreamHandler`, `FileHandler` и форматирования). При импорте пакета выполняются только заголовок функции и импорты (3 строки, 18%), а сама настройка логгера не вызывается, так как в тестах декоратора `@log_calls` использовалась встроенная фикстура `caplog`.
* **Почему так произошло:** `setup_logging()` относится к инфраструктурному уровню (настройка записи в системный файл `data/app.log` при запуске CLI-утилиты), а вся бизнес-логика (фабрики, декораторы, анализатор, конвейер) покрыта на **100%**.
* **Как улучшить покрытие до 100%:** добавить модульный тест для `setup_logging(tmp_path / "test.log", verbose=True)` с использованием фикстуры `tmp_path`, который проверит создание файла лога и установку уровней `DEBUG` и `INFO`.

# link_checker

Утилита для асинхронной проверки статуса HTTP-адресов (URL) по списку.

## Описание

Программа принимает список URL-адресов и проверяет их доступность, возвращая HTTP-статус коды.


## Требования

- Python >= 3.14
- Poetry (для управления зависимостями)

## Установка зависимостей

### Инициализация окружения

```bash
# Создание виртуального окружения и установка зависимостей
poetry install --no-interaction --no-ansi
```

### Установить только базовые зависимости (без dev)

```bash
poetry install --no-dev
```

## Запуск

### Проверка URL из командной строки

```bash
python -m src.main --urls "https://example.com" "https://another-site.org"
```

### Проверка по файлу со списком URL

Файл должен содержать по одному URL на строку. Комментарии (строки, начинающиеся с `#`) игнорируются.

```bash
python -m src.main -f urls.txt
```

### Ввод URL из stdin

Интерактивный режим — ввод завершается пустой строкой:

```bash
python -m src.main
```

Или перенаправление:

```bash
cat urls.txt | python -m src.main
```

## Опции запуска

```
--urls      Список URL адресов для проверки (через пробел)
-f, --file  Путь к файлу со списком URL (по одному на строку)
```

## Структура проекта

```
link_checker/
├── src/
│   ├── __init__.py
│   └── main.py              # Точка входа в приложение
├── poetry.lock
├── pyproject.toml           # Конфигурация проекта и зависимостей
└── README.md
```

## Зависимости

### Базовые (production)

- `aiohttp` — асинхронный HTTP-клиент
- `loguru` — логирование

### Development

- `pytest` / `pytest-asyncio` — тесты
- `flake8`, `black`, `isort`, `ruff` — форматирование и линтинг

## Примеры использования

```bash
# Проверка нескольких URL напрямую
poetry run python -m src.main --urls "https://api.github.com" "https://jsonplaceholder.typicode.com"

# Проверка из файла
cat urls.txt
# https://example.com
# https://test.org
# https://broken.example

poetry run python -m src.main -f urls.txt
```

import argparse
import asyncio
import os
import sys

from loguru import logger

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.services.link_checker_service import LinkCheckerService


def parse_args():
    parser = argparse.ArgumentParser(description="Проверка статуса списка URL адресов")
    parser.add_argument("--urls", nargs="+", help="Список URL адресов для проверки (через пробел)")
    parser.add_argument("-f", "--file", help="Путь к файлу со списком URL (по одному на строку)")
    return parser.parse_args()


def read_urls_from_stdin() -> list[str]:
    """
    Читает URL из stdin.
    - В интерактивном режиме (терминал) — ввод завершается пустой строкой
      или Ctrl+D / Ctrl+Z.
    - При пайпе/перенаправлении — читает до EOF.
    """
    is_tty = sys.stdin.isatty()

    if is_tty:
        print("Введите URL (каждый с новой строки). " "Пустая строка — завершить ввод:")
        sys.stdout.flush()

    urls: list[str] = []
    try:
        while True:
            line = input()
            url = line.strip()
            if not url:
                if is_tty:
                    # В интерактиве пустая строка = конец ввода
                    break
                continue
            urls.append(url)
    except EOFError:
        pass
    except KeyboardInterrupt:
        logger.error("\nВвод прерван пользователем.")

    return urls


def read_urls_from_file(path: str) -> list[str]:
    """Читает URL из файла, игнорируя пустые строки и комментарии (#)."""
    urls: list[str] = []

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            url = line.strip()
            if url and not url.startswith("#"):
                urls.append(url)

    return urls


async def main_async(urls: list[str]) -> None:
    if not urls:
        logger.info("Нет URL адресов для проверки.")
        return

    service = LinkCheckerService(urls)
    results = await service.check_urls_async()
    print("Результаты проверки:")
    for url, status in results:
        logger.info(f"{url} -> {status}")


def main():
    args = parse_args()

    if args.urls:
        urls = args.urls
    elif args.file:
        urls = read_urls_from_file(args.file)
    else:
        urls = read_urls_from_stdin()

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        loop.run_until_complete(main_async(urls))
    finally:
        loop.close()


if __name__ == "__main__":
    main()

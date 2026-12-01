import asyncio

from aiohttp import ClientSession, ClientTimeout, TCPConnector
from loguru import logger


class LinkCheckerService:
    def __init__(self, urls: list[str], timeout_s: int = 10, max_concurrent: int = 5) -> None:
        self._urls = urls
        self._timeout = timeout_s
        self._max_concurrent = max_concurrent

    async def check_urls_async(
        self,
    ) -> list[tuple[str, int]]:
        """
        Асинхронно проверяет список URL адресов.
        """

        connector = TCPConnector(limit=self._max_concurrent, ttl_dns_cache=300)
        session = ClientSession(connector=connector)

        async with session:
            tasks = [self._check_url(session, url) for url in self._urls]

            logger.info("Проверка началась")
            results = await asyncio.gather(*tasks)
            logger.info("Проверка закончилась")

            return [(url, status) for url, status in results if status != 200]

    async def _check_url(self, session: ClientSession, url: str) -> tuple[str, int]:
        """Выполняет запрос к URL и возвращает (url, status_code)."""

        try:
            async with session.get(url, timeout=ClientTimeout(total=self._timeout)) as response:
                return url, response.status
        except OSError, asyncio.TimeoutError:
            return url, 500
        except Exception as e:
            logger.error(url, e)
            return url, 500

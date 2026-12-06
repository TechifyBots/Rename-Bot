import asyncio
import logging
import time
from urllib.parse import parse_qs, urlencode, urlsplit, urlunsplit

import aiohttp

logger = logging.getLogger(__name__)

# A full probe saturates the link for a few seconds; running it on every status
# page view would hurt the very traffic it reports on.
CACHE_TTL = 600
PROBE_TIMEOUT = 60
# Cloudflare's speed-test endpoint returns exactly the requested byte count,
# no key or native binary needed.
DOWN_URL = "https://speed.cloudflare.com/__down?bytes=10000000"


class SpeedResult:
    __slots__ = ("speed", "ping", "server", "measured_at")

    def __init__(self, speed=None, ping=None, server=None):
        self.speed = speed  # download Mbps or None when the probe failed
        self.ping = ping  # ms or None
        self.server = server
        self.measured_at = time.time()

    def label(self) -> str:
        return f"{self.speed:.2f} Mbps" if self.speed is not None else "N/A"

    def is_fresh(self) -> bool:
        return time.time() - self.measured_at < CACHE_TTL


_result: SpeedResult | None = None
_lock = asyncio.Lock()


def _with_bytes(url: str, n: int) -> str:
    parts = urlsplit(url)
    query = parse_qs(parts.query)
    query["bytes"] = [str(n)]
    return urlunsplit(parts._replace(query=urlencode(query, doseq=True)))


async def _ping_ms(session: aiohttp.ClientSession, url: str) -> float | None:
    try:
        start = time.monotonic()
        async with session.get(
            _with_bytes(url, 1), timeout=aiohttp.ClientTimeout(total=10)
        ) as resp:
            await resp.read()
        return (time.monotonic() - start) * 1000
    except Exception:
        return None


async def _measure(url: str | None = None) -> SpeedResult:
    url = url or DOWN_URL
    ping = None
    received = 0
    elapsed = 0.0
    try:
        timeout = aiohttp.ClientTimeout(total=PROBE_TIMEOUT)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            ping = await _ping_ms(session, url)
            start = time.monotonic()
            try:
                async with session.get(url) as resp:
                    resp.raise_for_status()
                    async for chunk in resp.content.iter_chunked(64 * 1024):
                        received += len(chunk)
            finally:
                elapsed = time.monotonic() - start
    except Exception as e:
        if not received:
            logger.warning("speed probe failed: %s", e)
            return SpeedResult()
        logger.warning("speed probe stopped early after %s bytes: %s", received, e)

    if not received or elapsed <= 0:
        return SpeedResult()
    speed = received * 8 / elapsed / 1_000_000
    return SpeedResult(speed=speed, ping=ping, server="Cloudflare")


async def network_speed() -> SpeedResult:
    """Latest download-throughput result, refreshed at most every CACHE_TTL seconds."""
    global _result
    if _result is not None and _result.is_fresh():
        return _result
    async with _lock:
        if _result is not None and _result.is_fresh():
            return _result
        _result = await _measure()
        return _result


async def network_speed_label() -> str:
    'Like "33.60 Mbps (Cloudflare)" or "N/A"; never raises.'
    result = await network_speed()
    label = result.label()
    if result.server:
        label += f" ({result.server})"
    return label

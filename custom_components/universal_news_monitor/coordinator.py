"""RSS and Atom data coordinator for Universal News Monitor."""
from __future__ import annotations

import asyncio
import logging
import re
import xml.etree.ElementTree as ET
from datetime import timedelta
from html import unescape
from urllib.parse import urlparse

import aiohttp
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DOMAIN, MAX_ARTICLES, REQUEST_TIMEOUT

_LOGGER = logging.getLogger(__name__)
_TAG_RE = re.compile(r"<[^>]+>")
_IMAGE_RE = re.compile(r'<img[^>]+src=["\']([^"\']+)["\']', re.IGNORECASE)


def _local_name(tag: str) -> str:
    """Return an XML local name without its namespace."""
    return tag.rsplit("}", 1)[-1].lower()


def _first_text(element: ET.Element, names: set[str]) -> str:
    """Return text from the first matching direct child."""
    for child in element:
        if _local_name(child.tag) in names:
            return " ".join("".join(child.itertext()).split()).strip()
    return ""


def _first_raw(element: ET.Element, names: set[str]) -> str:
    """Return raw text from the first matching direct child."""
    for child in element:
        if _local_name(child.tag) in names:
            return child.text or ""
    return ""


def _clean_summary(value: str) -> str:
    """Convert HTML description to readable text."""
    value = unescape(value or "")
    value = re.sub(r"<br\s*/?>", " ", value, flags=re.IGNORECASE)
    value = _TAG_RE.sub(" ", value)
    return re.sub(r"\s+", " ", value).strip()


def _valid_url(value: str) -> bool:
    """Check that a link is an HTTP(S) URL."""
    return urlparse(value).scheme in {"http", "https"}


def _entry_link(item: ET.Element) -> str:
    """Read RSS link or Atom alternate link."""
    rss_link = _first_text(item, {"link"})
    if rss_link and _valid_url(rss_link):
        return rss_link
    for child in item:
        if _local_name(child.tag) == "link":
            href = child.attrib.get("href", "")
            rel = child.attrib.get("rel", "alternate")
            if rel == "alternate" and _valid_url(href):
                return href
    return ""


def _extract_image(item: ET.Element, raw_description: str) -> str | None:
    """Extract images from common RSS and Atom metadata."""
    for child in item.iter():
        tag = _local_name(child.tag)
        url = child.attrib.get("url") or child.attrib.get("href")
        if tag in {"thumbnail", "content", "enclosure", "logo"} and url:
            media_type = child.attrib.get("type", "")
            if tag != "enclosure" or media_type.startswith("image/"):
                if _valid_url(url):
                    return url
    match = _IMAGE_RE.search(raw_description or "")
    if match:
        url = unescape(match.group(1))
        if _valid_url(url):
            return url
    return None


def _parse_feed(xml_text: str, feed: dict) -> list[dict]:
    """Parse RSS 2.0, RDF/RSS 1.0 and Atom feeds."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as err:
        raise UpdateFailed(f"Invalid XML from {feed['name']}") from err

    articles: list[dict] = []
    for item in root.iter():
        tag = _local_name(item.tag)
        if tag not in {"item", "entry"}:
            continue

        title = _first_text(item, {"title"})
        link = _entry_link(item)
        summary = _first_text(item, {"description", "summary", "subtitle", "content"})
        raw_summary = _first_raw(item, {"description", "summary", "content"})
        published = _first_text(item, {"pubdate", "published", "updated", "date"})
        article_id = _first_text(item, {"guid", "id"}) or link

        if not title or not link:
            continue

        articles.append({
            "id": article_id,
            "title": title,
            "summary": _clean_summary(summary),
            "link": link,
            "published": published,
            "image": _extract_image(item, raw_summary),
            "source": feed["name"],
            "feed": feed["id"],
            "feed_name": feed["name"],
        })
        if len(articles) >= MAX_ARTICLES:
            break
    return articles


class UniversalNewsCoordinator(DataUpdateCoordinator):
    """Fetch configured feeds independently."""

    def __init__(self, hass, interval: timedelta, feeds: list[dict]) -> None:
        self.session = async_get_clientsession(hass)
        self.feeds = feeds
        super().__init__(
            hass, _LOGGER, name=DOMAIN, update_interval=interval
        )

    async def _fetch_feed(self, feed: dict) -> dict:
        """Fetch one feed without affecting the others."""
        timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
        try:
            async with self.session.get(
                feed["url"],
                timeout=timeout,
                headers={"User-Agent": "HomeAssistant-Universal-News-Monitor/0.1.0"},
            ) as response:
                response.raise_for_status()
                body = await response.text()
            return {
                "articles": _parse_feed(body, feed),
                "error": None,
                "url": feed["url"],
            }
        except (aiohttp.ClientError, asyncio.TimeoutError, UpdateFailed) as err:
            _LOGGER.warning("Unable to update %s: %s", feed["name"], err)
            return {"articles": [], "error": str(err), "url": feed["url"]}

    async def _async_update_data(self) -> dict:
        """Update all configured feeds concurrently."""
        results = await asyncio.gather(
            *(self._fetch_feed(feed) for feed in self.feeds)
        )
        data = {}
        for feed, result in zip(self.feeds, results):
            key = feed["id"]
            previous = (self.data or {}).get(key, {})
            if result["error"] and previous.get("articles"):
                result["articles"] = previous["articles"]
            result["last_error"] = result["error"]
            data[key] = result

        if all(item["error"] for item in data.values()) and not any(
            (self.data or {}).get(key, {}).get("articles") for key in data
        ):
            raise UpdateFailed("All configured news feeds are unavailable")
        return data

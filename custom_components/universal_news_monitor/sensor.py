"""Sensors for Universal News Monitor."""
from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import UniversalNewsCoordinator


async def async_setup_entry(hass, entry, async_add_entities):
    """Create one sensor for each configured feed."""
    coordinator: UniversalNewsCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        UniversalNewsFeedSensor(coordinator, feed)
        for feed in coordinator.feeds
    )


class UniversalNewsFeedSensor(CoordinatorEntity, SensorEntity):
    """Expose the latest articles from one configured feed."""

    _attr_icon = "mdi:newspaper-variant-multiple"

    def __init__(self, coordinator, feed: dict) -> None:
        super().__init__(coordinator)
        self.feed = feed
        self.feed_id = feed["id"]
        self._attr_unique_id = f"{DOMAIN}_{self.feed_id}_headlines"
        self._attr_name = f"{feed['name']} Headlines"
        self._attr_suggested_object_id = f"{DOMAIN}_{self.feed_id}_headlines"

    @property
    def native_value(self):
        """Return the number of available articles."""
        return len(self.coordinator.data.get(self.feed_id, {}).get("articles", []))

    @property
    def extra_state_attributes(self):
        """Expose articles and feed health."""
        result = self.coordinator.data.get(self.feed_id, {})
        return {
            "articles": result.get("articles", []),
            "feed_name": self.feed["name"],
            "feed_url": result.get("url", self.feed["url"]),
            "last_error": result.get("last_error"),
            "article_count": len(result.get("articles", [])),
        }

    @property
    def device_info(self):
        """Group all feed sensors under one integration device."""
        return {
            "identifiers": {(DOMAIN, "news_feeds")},
            "name": "Universal News Monitor",
            "manufacturer": "RSS and Atom feeds",
            "model": "News feed aggregator",
        }

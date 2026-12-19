"""Config and options flows for Universal News Monitor."""
from __future__ import annotations

import re
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback

from .const import (
    CONF_FEEDS,
    CONF_SCAN_INTERVAL,
    DEFAULT_FEEDS,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)

_ID_RE = re.compile(r"[^a-z0-9_]+")


def _feed_id(name: str) -> str:
    """Create a readable stable identifier from a feed name."""
    value = _ID_RE.sub("_", name.lower().strip()).strip("_")
    return value or "feed"


def _normalise_feeds(feeds: list[dict]) -> list[dict]:
    """Validate, normalise and de-duplicate configured feeds."""
    normalised = []
    seen_ids = set()
    seen_urls = set()
    for raw in feeds:
        name = str(raw.get("name", "")).strip()
        url = str(raw.get("url", "")).strip()
        if not name or not url or not url.startswith(("https://", "http://")):
            continue
        feed_id = str(raw.get("id") or _feed_id(name)).strip()
        base_id = feed_id
        suffix = 2
        while feed_id in seen_ids:
            feed_id = f"{base_id}_{suffix}"
            suffix += 1
        if url.rstrip("/") in seen_urls:
            continue
        seen_ids.add(feed_id)
        seen_urls.add(url.rstrip("/"))
        normalised.append({"id": feed_id, "name": name, "url": url})
    return normalised


class UniversalNewsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Set up Universal News Monitor."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Create the initial feed collection."""
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")
        if user_input is not None:
            feeds = [
                {"id": "main", "name": user_input["main_name"].strip(), "url": user_input["main_url"].strip()},
                {"id": "local", "name": user_input["local_name"].strip(), "url": user_input["local_url"].strip()},
            ]
            feeds = _normalise_feeds(feeds)
            if not feeds:
                return self.async_abort(reason="no_valid_feeds")
            return self.async_create_entry(title="Universal News Monitor", data={CONF_FEEDS: feeds})
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required("main_name", default="Main News"): str,
                vol.Required("main_url", default="https://feeds.bbci.co.uk/news/uk/rss.xml"): vol.All(str, vol.Match(r"^https?://\S+$")),
                vol.Required("local_name", default="Local News"): str,
                vol.Required("local_url", default="https://feeds.bbci.co.uk/news/england/stoke_and_staffordshire/rss.xml"): vol.All(str, vol.Match(r"^https?://\S+$")),
            }),
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Return the options flow."""
        return UniversalNewsOptionsFlow()


class UniversalNewsOptionsFlow(config_entries.OptionsFlow):
    """Manage feeds and refresh interval."""

    def __init__(self):
        self._feeds: list[dict] = []

    async def async_step_init(self, user_input=None):
        """Show feed management menu."""
        return self.async_show_menu(
            step_id="init",
            menu_options=["feeds", "add_feed", "interval"],
        )

    async def async_step_feeds(self, user_input=None):
        """Show existing feeds."""
        feeds = self.config_entry.options.get(
            CONF_FEEDS, self.config_entry.data.get(CONF_FEEDS, [])
        )
        if user_input is not None:
            action = user_input["action"]
            if action == "done":
                return self.async_create_entry(
                    title="", data={
                        CONF_FEEDS: _normalise_feeds(feeds),
                        CONF_SCAN_INTERVAL: self.config_entry.options.get(
                            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
                        ),
                    }
                )
            if action.startswith("remove:"):
                remove_id = action.split(":", 1)[1]
                feeds = [item for item in feeds if item["id"] != remove_id]
                self.hass.config_entries.async_update_entry(
                    self.config_entry,
                    options={**self.config_entry.options, CONF_FEEDS: feeds},
                )
                return await self.async_step_feeds()
        choices = {"done": "Save and finish"}
        choices.update({f"remove:{item['id']}": f"Remove {item['name']}" for item in feeds})
        return self.async_show_form(
            step_id="feeds",
            data_schema=vol.Schema({vol.Required("action", default="done"): vol.In(choices)}),
        )

    async def async_step_add_feed(self, user_input=None):
        """Add another feed."""
        if user_input is not None:
            feeds = self.config_entry.options.get(
                CONF_FEEDS, self.config_entry.data.get(CONF_FEEDS, [])
            )
            feeds = list(feeds) + [{
                "id": _feed_id(user_input["name"]),
                "name": user_input["name"].strip(),
                "url": user_input["url"].strip(),
            }]
            feeds = _normalise_feeds(feeds)
            return self.async_create_entry(
                title="", data={
                    CONF_FEEDS: feeds,
                    CONF_SCAN_INTERVAL: self.config_entry.options.get(
                        CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
                    ),
                }
            )
        return self.async_show_form(
            step_id="add_feed",
            data_schema=vol.Schema({
                vol.Required("name"): str,
                vol.Required("url"): vol.All(str, vol.Match(r"^https?://\S+$")),
            }),
        )

    async def async_step_interval(self, user_input=None):
        """Change refresh interval."""
        if user_input is not None:
            feeds = self.config_entry.options.get(
                CONF_FEEDS, self.config_entry.data.get(CONF_FEEDS, [])
            )
            return self.async_create_entry(
                title="", data={
                    CONF_FEEDS: feeds,
                    CONF_SCAN_INTERVAL: user_input[CONF_SCAN_INTERVAL],
                }
            )
        current = self.config_entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
        return self.async_show_form(
            step_id="interval",
            data_schema=vol.Schema({
                vol.Required(CONF_SCAN_INTERVAL, default=current): vol.All(
                    vol.Coerce(int), vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL)
                )
            }),
        )

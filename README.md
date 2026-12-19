# Universal News Monitor

A Home Assistant custom integration that collects multiple RSS and Atom news feeds and exposes each feed as its own sensor.

## Features

- Add as many named feeds as you need.
- RSS and Atom feed parsing.
- Main and local feeds are configured during initial setup.
- Add and remove feeds later through the integration options.
- Independent feed fetching: one unavailable publisher does not block other feeds.
- Retains the last successful articles for a feed during temporary outages.
- Configurable refresh interval (5–60 minutes; default 15).
- Article title, summary, URL, publication date and image URL exposed as sensor attributes.
- No API key or paid subscription required for standard public RSS/Atom feeds.

## Installation

### Manual installation

1. Copy `custom_components/universal_news_monitor` into `config/custom_components/`.
2. Restart Home Assistant.
3. Go to Settings → Devices & services → Add integration.
4. Search for **Universal News Monitor**.
5. Enter a name and feed URL for your main and local news sources.

You can add more feeds later from the integration's options.

## Sensors

One sensor is created per feed. The entity ID is based on its feed identifier, for example:

- `sensor.universal_news_monitor_main_headlines`
- `sensor.universal_news_monitor_local_headlines`

The sensor state is the number of available articles. The `articles` attribute contains article objects with `id`, `title`, `summary`, `link`, `published`, `image`, `source`, `feed` and `feed_name`.

Other attributes include `feed_name`, `feed_url`, `last_error` and `article_count`.

## Supported feed formats

The integration supports common RSS item feeds and Atom entry feeds. Feed URLs must be publicly reachable over HTTP or HTTPS from Home Assistant.

## Feed directory

Feed URLs are provided by their respective publishers. Check the publisher's website for its official RSS or Atom links and review its terms and attribution requirements before redistribution or commercial use.

## Development status

Initial development release (0.1.0). Runtime Home Assistant testing, feed edge-case testing, Hassfest and HACS validation are still required before considering this integration production-ready.

## License

MIT. See LICENSE.

# Universal News Monitor

A Home Assistant custom integration for collecting multiple RSS and Atom feeds and exposing each feed as its own sensor.

**Despite the name, this isn't limited to news.** You can use it with any publicly accessible, compatible RSS or Atom feed — for example blogs, podcasts, weather updates, sports results, traffic reports, government announcements, software releases, project updates and more. If a service publishes an RSS or Atom feed, Universal News Monitor can be used to bring its latest entries into Home Assistant.

## Features

- Add as many named feeds as you need.
- RSS and Atom feed parsing — suitable for news and many other kinds of regularly updated content.
- Use feeds from blogs, podcasts, weather services, sports sites, traffic and travel services, government sources, software projects and more.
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

The integration supports common RSS item feeds and Atom entry feeds. Atom is the other common feed format alongside RSS.

It is not restricted to news publishers or news articles. The feed's entries are exposed as generic items, so the integration can monitor any type of content published in a compatible feed. For example:

- **Blogs and websites:** new posts and articles.
- **Podcasts:** newly published episodes (where the podcast provides an RSS feed).
- **Weather and environment:** forecast updates, alerts and environmental reports.
- **Sports:** fixtures, results and club updates.
- **Traffic and travel:** service updates and disruption notices.
- **Technology:** software releases, changelogs and project updates.
- **Public services:** government announcements, consultations and local notices.

Feed URLs must be publicly reachable over HTTP or HTTPS from Home Assistant. A service must provide an RSS or Atom feed; this integration does not scrape ordinary webpages or create feeds for services that do not publish them.

## Example feeds

The following public feeds demonstrate both supported formats. Copy the URL into the feed URL field when adding a feed.

| Region | Format | Feed | URL |
|---|---|---|---|
| United Kingdom | RSS | BBC News – UK | `https://feeds.bbci.co.uk/news/uk/rss.xml` |
| United States | RSS | NPR – Top Stories | `https://feeds.npr.org/1001/rss.xml` |
| United Kingdom | Atom | GOV.UK – News and communications | `https://www.gov.uk/search/news-and-communications.atom` |
| United States | Atom | Google News – US top stories | `https://news.google.com/atom?hl=en-US&gl=US&ceid=US%3Aen&oc=11` |

The Google News URL is configured for US English editions (`hl=en-US`, `gl=US`, `ceid=US:en`). Google News results are aggregated from multiple publishers.

These are examples, not bundled defaults. Feed availability, content and publisher terms can change; check the source website if a feed stops updating.

## Finding more feeds

Websites and services across many subjects publish RSS or Atom feeds. Look for an RSS/Atom icon, a “Subscribe” link, or a feed link in the website footer. Some sites publish feeds for individual sections, categories, regions, products or search results.

For example, GOV.UK provides Atom feeds for news and filtered search results. Always use the feed URL supplied by the publisher where possible, and review its terms and attribution requirements before redistribution or commercial use.

## Development status

Initial development release (0.1.0). Hassfest and HACS automated validation have passed. Runtime testing on Home Assistant Core 2026.12.2 has confirmed RSS and Atom feed retrieval, adding and removing feeds, independent per-feed sensors, and configuration persistence across a Home Assistant restart. The integration is still an early release; additional testing across Home Assistant versions and different publishers is encouraged.

## License

MIT. See LICENSE.

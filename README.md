# GTA VI on TikTok

**What should Rockstar/Take-Two Interactive do next? And why with TikTok?**
A portfolio project and independent analysis by Haris Aerelle, November 2026. Not affiliated with Rockstar Games, Take-Two Interactive or TikTok.

* **Project page:** `index.html` (published with GitHub Pages)
* **Slides:** `gta6-tiktok-deck.pptx` and `gta6-tiktok-deck.pdf`
* **Data:** `gta6-tiktok-data.xlsx`, with one sheet per dataset and every slide number calculated as an Excel formula

## Findings

1. **Livestreaming records shattered:** 214.6M hours watched in two days, more than any game's whole first week. 91% of day-one viewing was outside the three biggest streamers.
2. **92%** of views on the ten most-viewed GTA VI videos came from outside Rockstar's accounts.
3. **7 of those ten were on TikTok**, with 61.3M views between them, and Rockstar posted none of them.
4. **UK Google searches rose 8×** on launch day, and many were buying questions.
5. **TikTok Shop buyers switched** to digital codes and gift cards at launch.

**Recommendations:** Spark Ads on fan clips; TikTok One Creator Marketplace; Branded Mission or TikTok Creative Challenge; TikTok Shop LIVE and affiliates.

## Files

```
data/raw/      tables exactly as copied from each source (never edited by hand)
data/clean/    cleaned tables, cleaning\_log.csv, derived\_metrics.csv (every number on the slides)
analysis/
  clean.py             raw -> clean (formats, flags, log)
  build.py             derived metrics, charts, index.html
  export\_workbook.py   gta6-tiktok-data.xlsx
  templates/           project page template
```

## Data and sources by slide

|Slide|Data files|Sources|
|-|-|-|
|2 Livestreaming|`streaming\_metrics.csv`, `streaming\_first\_week\_benchmarks.csv`, `campaign\_metrics.csv` (reveal peak)|[Streams Charts: hours watched](https://streamscharts.com/news/gta-6-beats-other-aaa-launches) · [Streams Charts: day-one recap](https://streamscharts.com/news/gta-6-day1-recap) · [PC Games: reveal peak](https://www.pcgames.de/GTA-6-Spiel-55239/News/Streaming-Rekord-mit-4-Millionen-Zuschauern-1552403/) · [Inven Global: platform split](https://www.invenglobal.com/articles/28854/gta-vi-sets-livestreaming-records-with-791m-peak-viewers-on-launch-day)|
|3 Top ten videos|`top\_videos\_nov5\_25.csv`|[Virlo](https://virlo.ai/trending/gta-6-marketing) · [Infegy](https://www.infegy.com/insight-brief/top-five-social-trends-from-gta-6-week-one)|
|4 TikTok videos|`top\_videos\_nov5\_25.csv`, `campaign\_metrics.csv`|[Virlo](https://virlo.ai/trending/gta-6-marketing) · [RockstarINTEL](https://rockstarintel.com/rockstar-games-makes-first-tiktok-with-gta-6-trailer-2/) · [Total Apex Gaming](https://totalapexgaming.com/?p=55683) · [Sportskeeda](https://www.sportskeeda.com/gta/news-gta-6-trailer-gained-223-5-million-cumulative-views-far-report)|
|5 UK searches|`uk\_search\_daily.csv`, `uk\_search\_terms.csv`|[Circulate Digital](https://circulatedigital.com/blog/gta-6-search-data/) (Google Trends UK scaled with Ahrefs)|
|6 TikTok Shop|`tiktok\_shop\_daily\_units.csv`, `tiktok\_shop\_gift\_cards.csv`|[FastMoss](https://www.fastmoss.com/blog/gta-6-tiktok-shop-launch-2026/)|
|7 TikTok tools|—|[TikTok One and Spark Ads](https://ads.tiktok.com/business/en-US/blog/tiktok-one-creative-platform) · [Branded Mission](https://ads.tiktok.com/help/article?aid=10009273) · [TikTok Creative Challenge](https://newsroom.tiktok.com/en-us/tiktok-creative-challenge)|
|9 Method|`cleaning\_log.csv`|The 7.88M peak that was replaced: [Dot Esports](https://dotesports.com/gta/news/gta-6-twitch-viewership-record)|

## Cleaning, in short

* Text turned into numbers: "7,915,475", "125.47M" and "52.3 million hours (41.7%)" became plain numbers, with percentages in their own column.
* One date format throughout (2026-11-19).
* Flags on anything preliminary or partial: the GTA VI streaming total covers under two days, and Friday's search figure is counted to 14:00 only.
* Conflicting figures settled and logged: the launch-week streaming total was dropped because the live page showed two values, and a news site's 7.88M peak was replaced with Streams Charts' own 7.91M.
* The top-video and TikTok Shop tables were short, so they were typed directly into `data/clean/` in the same format.

## Rebuild

```bash
python3 analysis/clean.py
python3 analysis/build.py
python3 analysis/export\_workbook.py   # needs: pip install openpyxl
```

## Limitations \& Disclaimer/Misc.

Streaming figures are preliminary. Top-video data covers ten videos from one tracker. TikTok Shop data is US-only. Search figures are third-party estimates built on Google Trends; the next step is to download the raw Trends CSV. There was no access to Rockstar's or TikTok's own data. Data sources found and scraped with the assistance of Anthropic’s Claude Opus 5.5. Python scripts written partially with Claude Code and the two images in Slide One were generated with Opus 5.5. Subject of analysis, source integrity analysis and fact checking, editing and amending of the Python scripts, chart generation, write-up, and analysis conducted entirely by me; the latter based entirely off of my studies of the Media Buying Path courses available on TikTok Academy.


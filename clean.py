"""Step 1: turn the raw tables (copied from each source as-is) into clean CSVs.

Covers the livestreaming (slide 2) and UK search (slide 5) data, which were copied
from their sources as tables. The top-video and TikTok Shop data (slides 3, 4, 6)
were short enough to type straight into data/clean in a standard format.

Raw files in data/raw are never edited by hand. This script reads them, fixes
formats, flags anything excluded, and writes data/clean/*.csv plus a cleaning log.

Run from the repository root:  python3 analysis/clean.py
"""
import csv
import datetime as dt
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, CLEAN = ROOT / "data" / "raw", ROOT / "data" / "clean"
log = []


def read(name):
    with open(RAW / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, rows, fields):
    with open(CLEAN / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def note(dataset, step, detail):
    log.append({"dataset": dataset, "step": step, "detail": detail})


def to_number(text):
    """'7,915,475' -> 7915475; '125.47M' / '52.3 million' -> 125470000 / 52300000."""
    t = text.replace(",", "").replace("$", "").strip()
    m = re.search(r"(-?\d+(?:\.\d+)?)\s*(M|million|B|billion)?", t, re.I)
    n = float(m.group(1))
    unit = (m.group(2) or "").lower()
    if unit in ("m", "million"):
        n *= 1e6
    elif unit in ("b", "billion"):
        n *= 1e9
    return round(n, 2)


def us_date(text):  # used for the streaming benchmark dates
    """'Nov 20, 2026' -> '2026-11-20'."""
    return dt.datetime.strptime(text.strip(), "%b %d, %Y").date().isoformat()


# ------------------------------------------------------------------ streaming
stream = []
for r in read("streaming_streamscharts.csv"):
    share = re.search(r"\((\d+(?:\.\d+)?)%\)", r["value"])
    include, note_txt = "yes", r["note"]
    if r["period"] == "Launch week":
        include = "no"
    stream.append({"metric": r["metric"], "platform": r["platform"], "period": r["period"],
                   "value": to_number(r["value"]), "share_pct": share.group(1) if share else "",
                   "preliminary": "yes" if "*" in r["value"] or "Preliminary" in r["note"] else "no",
                   "included": include, "note": note_txt, "source": r["source"], "url": r["url"]})
note("streaming_metrics", "Formats", "'7,915,475' / '125.47M' / '52.3 million hours (41.7%)' -> plain numbers; share % moved to its own column")
note("streaming_metrics", "Exclude", "Launch-week total excluded: the live page showed both 365.3M and 387.42M. Used the fixed two-day figure (214.63M) instead")
note("streaming_metrics", "Replace", "Swapped secondhand launch peak (7.88M, Dot Esports) for Streams Charts' own 7,915,475")
write("streaming_metrics.csv", stream, ["metric", "platform", "period", "value", "share_pct", "preliminary", "included", "note", "source", "url"])

bench = []
for r in read("streaming_first_week_benchmarks.csv"):
    d = r["Date"]
    month = us_date(d)[:7] if "," in d else dt.datetime.strptime(d, "%b %Y").strftime("%Y-%m")
    bench.append({"game": r["Game"], "release_month": month, "hours_watched": to_number(r["Hours Watched"]),
                  "note": "First two days only (preliminary) - other games are full first week" if "*" in r["Hours Watched"] else ""})
note("streaming_benchmarks", "Formats", "'Apr 2020' -> 2020-04; '150.48M' -> 150480000; asterisk turned into a note")
note("streaming_benchmarks", "Caveat", "Overwatch 2 and Cyberpunk 2077 both show 46.54M in the source - possible typo, kept as published")
write("streaming_first_week_benchmarks.csv", bench, ["game", "release_month", "hours_watched", "note"])

# --------------------------------------------------------------------- search
daily = []
for r in read("uk_search_daily_circulate.csv"):
    day = int(re.search(r"\d+", r["Day"]).group())
    daily.append({"date": f"2026-11-{day:02d}", "searches_est": int(r["Estimated searches"].replace(",", "")),
                  "partial_day": "yes" if "to 14:00" in r["Day"] else "no", "launch_day": "yes" if "launch" in r["Day"] else "no"})
note("uk_search_daily", "Formats", "'Thu 19 Nov (launch)' -> 2026-11-19 plus a launch_day flag; '(to 14:00)' -> partial_day flag")
note("uk_search_daily", "Caveat", "Estimates by Circulate Digital: Google Trends (UK) scaled by Ahrefs volumes. Raw Google Trends CSV could not be downloaded automatically")
write("uk_search_daily.csv", daily, ["date", "searches_est", "partial_day", "launch_day"])

INTENT = {"gta 6": "Head term", "gta 6 release date": "When can I play?", "gta 6 price": "Buying & platform",
          "gta 6 controller": "Buying & platform", "gta 6 xbox": "Buying & platform", "gta 6 ps5": "Buying & platform",
          "gta 6 ultimate edition": "Buying & platform", "gta 6 pc": "Buying & platform",
          "gta 6 leak": "Game content", "gta 6 map": "Game content", "lucia gta 6": "Game content", "gta 6 online": "Game content"}
terms = [{"term": r["Search term"], "monthly_uk_searches": int(r["Monthly UK searches"].replace(",", "")),
          "intent": INTENT[r["Search term"]]} for r in read("uk_search_terms_circulate.csv")]
note("uk_search_terms", "Categorise", "Tagged each search term by intent (When can I play? / Buying & platform / Game content) by hand")
write("uk_search_terms.csv", terms, ["term", "monthly_uk_searches", "intent"])

write("cleaning_log.csv", log, ["dataset", "step", "detail"])
print(f"Cleaned {len(stream)} streaming rows, {len(bench)} benchmarks, {len(daily)} search days, "
      f"{len(terms)} search terms. Log: {len(log)} steps")

"""Step 3: export every dataset behind the deck into one Excel workbook.

Data values are typed in blue (taken from sources); calculated cells are black
Excel formulas, so the workbook recalculates if you change an input.

Run from the repository root:  python3 analysis/export_workbook.py
"""
import csv
import datetime as dt
import pathlib

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLEAN, RAW = ROOT / "data" / "clean", ROOT / "data" / "raw"
OUT = ROOT / "gta6-tiktok-data.xlsx"

F = "Arial"
BLUE = Font(name=F, color="0000FF", size=10)
BLACK = Font(name=F, color="000000", size=10)
HEAD = Font(name=F, bold=True, color="FFFFFF", size=10)
HEAD_FILL = PatternFill("solid", fgColor="1F2328")
NOTE = Font(name=F, italic=True, color="5D636B", size=9)
TITLE = Font(name=F, bold=True, size=13)


def read(folder, name):
    with open(folder / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        f = float(v)
        return int(f) if f.is_integer() and "." not in v else f
    except (TypeError, ValueError):
        return v


def as_date(v):
    try:
        return dt.date.fromisoformat(v)
    except (TypeError, ValueError):
        return v


wb = Workbook()
wb.remove(wb.active)


def sheet(name, rows, cols, headers=None, widths=None, dates=(), formats=None, source=None, extra=None):
    """Write a data table. extra = list of (header, formula_template, number_format)."""
    ws = wb.create_sheet(name)
    hdrs = headers or cols
    extra = extra or []
    for j, h in enumerate(list(hdrs) + [e[0] for e in extra], 1):
        c = ws.cell(1, j, h)
        c.font, c.fill = HEAD, HEAD_FILL
    for i, r in enumerate(rows, 2):
        for j, k in enumerate(cols, 1):
            v = as_date(r[k]) if k in dates else num(r[k])
            c = ws.cell(i, j, v if v != "" else None)
            c.font = BLUE
            if k in dates and isinstance(v, dt.date):
                c.number_format = "yyyy-mm-dd"
            if formats and k in formats:
                c.number_format = formats[k]
        for j, (_, tpl, fmt) in enumerate(extra, len(cols) + 1):
            c = ws.cell(i, j, tpl.format(r=i))
            c.font, c.number_format = BLACK, fmt
    last = len(rows) + 1
    if source:
        ws.cell(last + 2, 1, source).font = NOTE
    for j, w in enumerate(widths or [], 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = "A2"
    return ws, last


# ---------------------------------------------------------------- read me
ws = wb.create_sheet("Read_me")
lines = [
    ("GTA VI on TikTok: the data behind each slide", TITLE),
    ("A portfolio project and independent analysis by Haris Aerelle. Data collected 23-25 November 2026 from public sources.", BLACK),
    ("", BLACK),
    ("How to read this workbook", Font(name=F, bold=True, size=11)),
    ("Blue text = a value taken from a source (each row or sheet says which). Black text = an Excel formula.", BLACK),
    ("Derived_metrics: every number quoted on the slides, calculated with formulas from the data sheets, with the slide it appears on.", BLACK),
    ("Slide 2 (livestreaming): Streaming, Stream_bench, Context", BLACK),
    ("Slides 3-4 (top videos): Top_videos, Context", BLACK),
    ("Slide 5 (UK search): Search_daily, Search_terms", BLACK),
    ("Slide 6 (TikTok Shop): Shop_daily, Gift_cards", BLACK),
    ("Cleaning_log: every change made between the raw tables and the cleaned ones. Raw_ sheets: the tables exactly as copied.", BLACK),
    ("", BLACK),
    ("Caveats", Font(name=F, bold=True, size=11)),
    ("Streaming figures are preliminary. Top-video data covers ten videos. TikTok Shop data is US-only. Search figures are", BLACK),
    ("  third-party estimates built on Google Trends. Rows marked included = no are not used.", BLACK),
]
for i, (t, f) in enumerate(lines, 1):
    ws.cell(i, 1, t).font = f
ws.column_dimensions["A"].width = 120

# ---------------------------------------------------------------- data
stream = read(CLEAN, "streaming_metrics.csv")
for r in stream:
    r["share_pct"] = float(r["share_pct"]) / 100 if r["share_pct"] else ""
sheet("Streaming", stream, ["metric", "platform", "period", "value", "share_pct", "preliminary", "included", "note", "source", "url"],
      headers=["metric", "platform", "period", "value", "share of hours", "preliminary", "included", "note", "source", "url"],
      widths=[24, 38, 34, 15, 13, 11, 9, 50, 34, 50], formats={"value": "#,##0", "share_pct": "0.0%"})
sheet("Stream_bench", read(CLEAN, "streaming_first_week_benchmarks.csv"), ["game", "release_month", "hours_watched", "note"],
      widths=[26, 14, 16, 60], formats={"hours_watched": "#,##0"},
      source="Source: Streams Charts (https://streamscharts.com/news/gta-6-beats-other-aaa-launches)")
sheet("Context", read(CLEAN, "campaign_metrics.csv"), ["date", "stage", "metric", "value", "unit", "scope", "source", "url", "note"],
      widths=[11, 22, 44, 14, 11, 26, 34, 50, 60], dates=("date",), formats={"value": "#,##0"})
vids = read(CLEAN, "top_videos_nov5_25.csv")
sheet("Top_videos", vids, ["creator", "platform", "views", "posted", "owner_type"], widths=[18, 11, 14, 12, 20, 14], dates=("posted",),
      formats={"views": "#,##0"}, extra=[("share of top 10", f"=C{{r}}/SUM($C$2:$C${len(vids) + 1})", "0.0%")],
      source="Source: Virlo, ten most-viewed GTA VI videos on TikTok and Instagram, 5-25 Nov 2026 (https://virlo.ai/trending/gta-6-marketing)")
sheet("Search_daily", read(CLEAN, "uk_search_daily.csv"), ["date", "searches_est", "partial_day", "launch_day"], widths=[12, 16, 12, 12],
      dates=("date",), formats={"searches_est": "#,##0"},
      source="Source: Circulate Digital - Google Trends (UK) scaled with Ahrefs volumes (https://circulatedigital.com/blog/gta-6-search-data/)")
sheet("Search_terms", read(CLEAN, "uk_search_terms.csv"), ["term", "monthly_uk_searches", "intent"], widths=[26, 20, 20],
      formats={"monthly_uk_searches": "#,##0"}, source="Source: Circulate Digital (Ahrefs, UK, November 2026). Intent tags added by hand.")
sheet("Shop_daily", read(CLEAN, "tiktok_shop_daily_units.csv"), ["date", "code_in_box_units", "digital_code_units"], widths=[12, 18, 18, 16],
      dates=("date",), extra=[("digital share", "=C{r}/(B{r}+C{r})", "0.0%")],
      source="Source: FastMoss, TikTok Shop US (https://www.fastmoss.com/blog/gta-6-tiktok-shop-launch-2026/)")
sheet("Gift_cards", read(CLEAN, "tiktok_shop_gift_cards.csv"), ["gift_card", "avg_daily_units_nov1_10", "units_nov19"],
      headers=["gift card", "avg daily units, 1-10 Nov", "units on launch day"], widths=[20, 22, 20, 14],
      extra=[("launch-day lift", "=C{r}/B{r}", '0.0"x"')], source="Source: FastMoss, TikTok Shop US")

# ---------------------------------------------------------------- derived metrics (formulas)
ws = wb.create_sheet("Derived_metrics", 1)
for j, h in enumerate(["Slide", "Metric", "Value", "How it's calculated"], 1):
    c = ws.cell(1, j, h)
    c.font, c.fill = HEAD, HEAD_FILL
ws.cell(2, 2, "Input: a normal day of UK searches (source's own estimate)").font = BLACK
ws.cell(2, 3, 14000).font = BLUE
ws.cell(2, 3).number_format = "#,##0"
ws.cell(2, 3).comment = Comment("Circulate Digital: 'Normal day: about 14,000.'", "data")
st = lambda metric, platform, period: f'SUMIFS(Streaming!$D:$D,Streaming!$A:$A,"{metric}",Streaming!$B:$B,"{platform}",Streaming!$C:$C,"{period}")'
day1 = st("Hours watched", "All tracked platforms", "First 24 hours")
top3 = "(" + "+".join(st("Hours watched", p, "First 24 hours") for p in ("IShowSpeed (YouTube + Twitch)", "TheBurntPeanut (YouTube + Kick + Twitch)", "alanzoka (Twitch)")) + ")"
rock = 'SUMIFS(Top_videos!$C:$C,Top_videos!$E:$E,"Rockstar (official)")'
launch = 'MATCH(DATE(2026,11,19),Shop_daily!$A:$A,0)'
metrics = [
    (2, "Hours watched in first two days", "=" + st("Hours watched", "All tracked platforms", "First two days"), "#,##0", "Streams Charts, preliminary"),
    (2, "Two days vs best previous full first week", "=" + st("Hours watched", "All tracked platforms", "First two days") + "/MAX(Stream_bench!$C$3:$C$12)", '0.0"x"', "214.63M / 150.48M"),
    (2, "Peak live viewers on launch day", "=" + st("Peak concurrent viewers", "All tracked platforms", "First 24 hours"), "#,##0", "Streams Charts day-1 recap"),
    (2, "Launch peak vs August gameplay reveal peak", "=" + st("Peak concurrent viewers", "All tracked platforms", "First 24 hours") + '/SUMIFS(Context!$D:$D,Context!$C:$C,"Peak concurrent reaction-stream viewers")', '0.0"x"', "7,915,475 / 3,970,738"),
    (2, "Top 3 streamers' share of day-one hours", f"={top3}/{day1}", "0.0%", "(4.47M + 3.89M + 3.11M) / 125.47M"),
    (2, "Day-one hours outside the top 3", f"=1-{top3}/{day1}", "0.0%", "1 - top 3 share"),
    (2, "Twitch share of day-one hours", '=SUMIFS(Streaming!$E:$E,Streaming!$B:$B,"Twitch",Streaming!$A:$A,"Hours watched")', "0.0%", "Streams Charts via Inven Global"),
    (2, "YouTube share of day-one hours", '=SUMIFS(Streaming!$E:$E,Streaming!$B:$B,"YouTube",Streaming!$A:$A,"Hours watched")', "0.0%", "Streams Charts via Inven Global"),
    (2, "Kick share of day-one hours", '=SUMIFS(Streaming!$E:$E,Streaming!$B:$B,"Kick",Streaming!$A:$A,"Hours watched")', "0.0%", "Streams Charts via Inven Global"),
    (3, "Total views of the ten most-viewed videos", "=SUM(Top_videos!$C:$C)", "#,##0", "Sum of the top 10"),
    (3, "Rockstar's share of those views", f"={rock}/SUM(Top_videos!$C:$C)", "0.0%", "Rockstar's one reel / total"),
    (3, "Share from outside Rockstar's accounts", f"=1-{rock}/SUM(Top_videos!$C:$C)", "0.0%", "1 - Rockstar's share"),
    (4, "Top-10 videos on TikTok", '=COUNTIFS(Top_videos!$B:$B,"TikTok")', "0", "Count of TikTok rows"),
    (4, "Views of those TikTok videos", '=SUMIFS(Top_videos!$C:$C,Top_videos!$B:$B,"TikTok")', "#,##0", "Sum of TikTok rows"),
    (4, "TikTok videos in the top 10 posted by Rockstar", '=COUNTIFS(Top_videos!$B:$B,"TikTok",Top_videos!$E:$E,"Rockstar (official)")', "0", "Count of Rockstar TikTok rows"),
    (4, "Biggest TikTok video", '=_xlfn.MAXIFS(Top_videos!$C:$C,Top_videos!$B:$B,"TikTok")', "#,##0", "@gta_6.2026"),
    (5, "UK searches on launch day vs a normal day", '=SUMIFS(Search_daily!$B:$B,Search_daily!$D:$D,"yes")/$C$2', '0.0"x"', "111,000 / normal-day input in C2"),
    (5, "UK searches: When can I play? (Nov)", '=SUMIFS(Search_terms!$B:$B,Search_terms!$C:$C,"When can I play?")', "#,##0", "Sum of tagged terms"),
    (5, "UK searches: Buying & platform (Nov)", '=SUMIFS(Search_terms!$B:$B,Search_terms!$C:$C,"Buying & platform")', "#,##0", "Sum of tagged terms"),
    (5, "UK searches: Game content (Nov)", '=SUMIFS(Search_terms!$B:$B,Search_terms!$C:$C,"Game content")', "#,##0", "Sum of tagged terms"),
    (6, "Digital share of game units, 13 Nov", "=INDEX(Shop_daily!$D:$D,MATCH(DATE(2026,11,13),Shop_daily!$A:$A,0))", "0.0%", "Digital / (boxed + digital)"),
    (6, "Digital share of game units, launch day", f"=INDEX(Shop_daily!$D:$D,{launch})", "0.0%", "Digital / (boxed + digital)"),
    (6, "Xbox gift cards vs game copies, launch day", f'=SUMIFS(Gift_cards!$C:$C,Gift_cards!$A:$A,"Xbox eGift")/(INDEX(Shop_daily!$B:$B,{launch})+INDEX(Shop_daily!$C:$C,{launch}))', '0.0"x"', "4,957 / 325"),
    (6, "Xbox gift card lift on launch day", '=SUMIFS(Gift_cards!$D:$D,Gift_cards!$A:$A,"Xbox eGift")', '0.0"x"', "Launch-day units / 1-10 Nov daily average"),
]
for i, (slide, name, formula, fmt, how) in enumerate(metrics, 3):
    ws.cell(i, 1, slide).font = BLACK
    ws.cell(i, 2, name).font = BLACK
    c = ws.cell(i, 3, formula)
    c.font, c.number_format = BLACK, fmt
    ws.cell(i, 4, how).font = NOTE
for col, w in zip("ABCD", (7, 48, 14, 56)):
    ws.column_dimensions[col].width = w
ws.freeze_panes = "A2"

# ---------------------------------------------------------------- log + raw
sheet("Cleaning_log", read(CLEAN, "cleaning_log.csv"), ["dataset", "step", "detail"], widths=[22, 12, 120])
for f in sorted(RAW.glob("*.csv")):
    rows = read(RAW, f.name)
    ws = wb.create_sheet(("Raw_" + f.stem.replace("_circulate", "").replace("_stockanalysis", "").replace("streaming_", "stream_").replace("_daily", "_day"))[:31])
    cols = list(rows[0].keys())
    for j, h in enumerate(cols, 1):
        c = ws.cell(1, j, h)
        c.font, c.fill = HEAD, HEAD_FILL
        ws.column_dimensions[get_column_letter(j)].width = 18
    for i, r in enumerate(rows, 2):
        for j, k in enumerate(cols, 1):
            c = ws.cell(i, j, r[k])
            c.font = BLUE
            c.number_format = "@"
    ws.cell(len(rows) + 3, 1, f"As copied from the source, stored as text: data/raw/{f.name}").font = NOTE

for w in wb.worksheets:
    for row in w.iter_rows():
        for c in row:
            if c.value is not None and c.font.name != F:
                c.font = Font(name=F, size=10)
            c.alignment = Alignment(vertical="top")
wb.save(OUT)
print("wrote", OUT, "-", len(wb.sheetnames), "sheets:", ", ".join(wb.sheetnames))

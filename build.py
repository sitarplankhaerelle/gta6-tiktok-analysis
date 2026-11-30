"""Step 2: compute every number in the deck and build the project page.

Reads data/clean/*.csv (made by clean.py), works out the derived metrics, writes
data/clean/derived_metrics.csv, draws the charts as inline SVG and writes index.html.

Run from the repository root:  python3 analysis/build.py
Standard library only.
"""
import csv
import html
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"
TPL = pathlib.Path(__file__).resolve().parent / "templates"

# Chart colours: validated for colour-blind separation on white. Orange and aqua
# are under 3:1 contrast, so every mark in those colours carries a text label.
BLUE, ORANGE, AQUA, GREY = "#257de0", "#f47230", "#00b894", "#b8b8b8"
INK, INK2, GRID = "#1f2328", "#626870", "#e6e6e6"
FONT = "font-family:Calibri,Carlito,system-ui,-apple-system,'Segoe UI',sans-serif"


def read(name):
    with open(CLEAN / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def esc(s):
    return html.escape(str(s), quote=True)


def fmt(n, unit=""):
    """3790000000 -> 3.79B, 200000000 -> 200M, 4213 -> 4,213."""
    n = float(n)
    for div, suf in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(n) >= div and (suf != "K" or abs(n) >= 1e4):
            v = n / div
            s = f"{v:.2f}" if v < 10 else f"{v:.1f}" if v < 100 else f"{v:.0f}"
            if "." in s:
                s = s.rstrip("0").rstrip(".")
            return f"{unit}{s}{suf}"
    return f"{unit}{n:,.0f}"


# ------------------------------------------------------------------ charts
def bar_path(x, y, w, h, r=4, left=False):
    """Horizontal bar, square at the baseline, rounded at the data end."""
    r = min(r, abs(w) / 2, h / 2)
    if not left:
        return (f"M{x},{y} H{x + w - r} Q{x + w},{y} {x + w},{y + r} "
                f"V{y + h - r} Q{x + w},{y + h} {x + w - r},{y + h} H{x} Z")
    return (f"M{x},{y} H{x - w + r} Q{x - w},{y} {x - w},{y + r} "
            f"V{y + h - r} Q{x - w},{y + h} {x - w + r},{y + h} H{x} Z")


def legend_svg(items, y=6):
    out, lx = [], 0
    for name, col in items:
        out.append(f'<rect x="{lx}" y="{y}" width="12" height="12" rx="3" fill="{col}"/>'
                   f'<text x="{lx + 18}" y="{y + 10.5}" font-size="13" fill="{INK2}">{esc(name)}</text>')
        lx += 30 + 7.2 * len(name)
    return "".join(out)


def hbar(rows, label_w=230, width=660, bar_h=26, gap=12, legend=None, aria=""):
    """rows: dicts with label, value, color, value_label, tip."""
    vmax = max(r["value"] for r in rows)
    plot_w = width - label_w - 120
    top = 34 if legend else 6
    height = top + len(rows) * (bar_h + gap) + 4
    out = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="{esc(aria)}" style="width:100%;height:auto;{FONT}">']
    if legend:
        out.append(legend_svg(legend))
    for i, r in enumerate(rows):
        y = top + i * (bar_h + gap)
        w = max(2, plot_w * r["value"] / vmax)
        out.append(f'<g class="mark"><title>{esc(r.get("tip", r["label"] + ": " + r["value_label"]))}</title>'
                   f'<rect x="0" y="{y - gap / 2}" width="{width}" height="{bar_h + gap}" fill="transparent"/>'
                   f'<text x="{label_w - 10}" y="{y + bar_h / 2 + 5}" font-size="14" text-anchor="end" fill="{INK}">{esc(r["label"])}</text>'
                   f'<path d="{bar_path(label_w, y, w, bar_h)}" fill="{r["color"]}"/>'
                   f'<text x="{label_w + w + 8}" y="{y + bar_h / 2 + 5}" font-size="14" font-weight="600" fill="{INK}">{esc(r["value_label"])}</text></g>')
    out.append(f'<line x1="{label_w}" x2="{label_w}" y1="{top - 4}" y2="{height}" stroke="{INK2}" stroke-width="1"/></svg>')
    return "".join(out)


def vbar(labels, values, highlight, width=660, height=300, aria="", note=None):
    """Single-series columns; the highlighted column is blue, the rest grey-blue."""
    left, bottom, top = 50, 40, 16
    pw, ph = width - left - 10, height - top - bottom
    vmax = max(values) * 1.12
    bw = pw / len(values) * 0.62
    out = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="{esc(aria)}" style="width:100%;height:auto;{FONT}">']
    for t in range(0, int(vmax) + 1, 25000):
        y = top + ph - ph * t / vmax
        out.append(f'<line x1="{left}" x2="{width - 10}" y1="{y}" y2="{y}" stroke="{GRID}"/>'
                   f'<text x="{left - 8}" y="{y + 4}" font-size="12" text-anchor="end" fill="{INK2}">{t // 1000}K</text>')
    for i, (lab, v) in enumerate(zip(labels, values)):
        cx = left + pw * (i + 0.5) / len(values)
        h = ph * v / vmax
        y = top + ph - h
        col = BLUE if i == highlight else "#9dc8f7"
        r = 4
        path = (f"M{cx - bw / 2},{top + ph} V{y + r} Q{cx - bw / 2},{y} {cx - bw / 2 + r},{y} "
                f"H{cx + bw / 2 - r} Q{cx + bw / 2},{y} {cx + bw / 2},{y + r} V{top + ph} Z")
        out.append(f'<g class="mark"><title>{esc(lab)}: about {v:,} searches</title><path d="{path}" fill="{col}"/>'
                   f'<text x="{cx}" y="{y - 6}" font-size="13" font-weight="600" text-anchor="middle" fill="{INK}">{fmt(v)}</text>'
                   f'<text x="{cx}" y="{height - 16}" font-size="12" text-anchor="middle" fill="{INK2}">{esc(lab)}</text></g>')
    if note:
        out.append(f'<text x="{width - 12}" y="{height - 2}" font-size="11" text-anchor="end" fill="{INK2}">{esc(note)}</text>')
    out.append("</svg>")
    return "".join(out)


def line2(xlabels, s1, s2, n1, n2, width=660, height=330, aria=""):
    left, right, top, bottom = 48, 150, 14, 34
    pw, ph = width - left - right, height - top - bottom
    vmax = 900
    xs = [left + pw * i / (len(xlabels) - 1) for i in range(len(xlabels))]
    ys = lambda v: top + ph - ph * v / vmax
    out = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="{esc(aria)}" style="width:100%;height:auto;{FONT}">']
    for t in range(0, vmax + 1, 300):
        out.append(f'<line x1="{left}" x2="{left + pw}" y1="{ys(t)}" y2="{ys(t)}" stroke="{GRID}"/>'
                   f'<text x="{left - 8}" y="{ys(t) + 4}" font-size="12" text-anchor="end" fill="{INK2}">{t}</text>')
    for x, lab in zip(xs, xlabels):
        out.append(f'<text x="{x}" y="{height - 10}" font-size="12" text-anchor="middle" fill="{INK2}">{esc(lab)}</text>')
    for series, col, name in ((s1, BLUE, n1), (s2, ORANGE, n2)):
        pts = " ".join(f"{x},{ys(v)}" for x, v in zip(xs, series))
        out.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.5" stroke-linejoin="round"/>')
        for x, v, lab in zip(xs, series, xlabels):
            out.append(f'<g class="mark"><title>{esc(name)} · {lab}: {v:,} units</title>'
                       f'<circle cx="{x}" cy="{ys(v)}" r="12" fill="transparent"/>'
                       f'<circle cx="{x}" cy="{ys(v)}" r="4.5" fill="{col}" stroke="#fff" stroke-width="2"/></g>')
        out.append(f'<text x="{xs[-1] + 12}" y="{ys(series[-1]) + 5}" font-size="13" font-weight="600" fill="{INK}">{esc(name)} ({series[-1]})</text>')
    pk = max(range(len(s1)), key=lambda i: s1[i])
    out.append(f'<text x="{xs[pk] + 10}" y="{ys(s1[pk]) + 4}" font-size="12" fill="{INK2}">Boxed copies peak five days before launch</text></svg>')
    return "".join(out)



def build():
    ctx = {r["metric"]: float(r["value"]) for r in read("campaign_metrics.csv")}
    stream = [r for r in read("streaming_metrics.csv") if r["included"] == "yes"]
    sval = lambda metric, platform, period: next(float(r["value"]) for r in stream
                                                 if r["metric"] == metric and r["platform"].startswith(platform) and r["period"] == period)
    sbench = read("streaming_first_week_benchmarks.csv")
    search, terms = read("uk_search_daily.csv"), read("uk_search_terms.csv")
    vids, shop, gifts = read("top_videos_nov5_25.csv"), read("tiktok_shop_daily_units.csv"), read("tiktok_shop_gift_cards.csv")

    # Slide 2: livestreaming
    two_day = sval("Hours watched", "All", "First two days")
    day1 = sval("Hours watched", "All", "First 24 hours")
    peak = sval("Peak concurrent viewers", "All", "First 24 hours")
    reveal = ctx["Peak concurrent reaction-stream viewers"]
    next_best = max(float(b["hours_watched"]) for b in sbench if not b["game"].startswith("GTA"))
    top3 = sum(sval("Hours watched", n, "First 24 hours") for n in ("IShowSpeed", "TheBurntPeanut", "alanzoka"))
    shares = {p: next(float(r["share_pct"]) for r in stream if r["platform"] == p and r["share_pct"]) for p in ("Twitch", "YouTube", "Kick")}
    # Slides 3-4: top videos
    total = sum(int(v["views"]) for v in vids)
    rock = sum(int(v["views"]) for v in vids if v["owner_type"].startswith("Rockstar"))
    tt = [v for v in vids if v["platform"] == "TikTok"]
    tt_views = sum(int(v["views"]) for v in tt)
    tt_rock = sum(1 for v in tt if v["owner_type"].startswith("Rockstar"))
    tt_top = max(int(v["views"]) for v in tt)
    # Slide 5: search
    normal = 14000  # the source's own "normal day" estimate
    launch_s = next(int(s["searches_est"]) for s in search if s["launch_day"] == "yes")
    by_intent = {}
    for t in terms:
        if t["intent"] != "Head term":
            by_intent[t["intent"]] = by_intent.get(t["intent"], 0) + int(t["monthly_uk_searches"])
    # Slide 6: TikTok Shop
    box = [int(r["code_in_box_units"]) for r in shop]
    dig = [int(r["digital_code_units"]) for r in shop]
    for g in gifts:
        g["lift"] = float(g["units_nov19"]) / float(g["avg_daily_units_nov1_10"])
    xbox = int(next(g for g in gifts if g["gift_card"] == "Xbox eGift")["units_nov19"])

    derived = [
        ("2", "Hours watched in first two days", f"{two_day / 1e6:.1f}M", "Streams Charts, preliminary"),
        ("2", "Two days vs best previous full first week", f"{two_day / next_best:.1f}x", f"{two_day / 1e6:.2f}M / {next_best / 1e6:.2f}M (Valorant closed beta)"),
        ("2", "Peak live viewers on launch day", f"{peak:,.0f}", "Streams Charts day-1 recap"),
        ("2", "Launch peak vs August gameplay reveal peak", f"{peak / reveal:.1f}x", f"{peak:,.0f} / {reveal:,.0f}"),
        ("2", "Top 3 streamers' share of day-one hours", f"{top3 / day1:.1%}", f"{top3 / 1e6:.2f}M / {day1 / 1e6:.2f}M"),
        ("2", "Day-one hours outside the top 3", f"{1 - top3 / day1:.1%}", "1 - top 3 share"),
        ("2", "Day-one split Twitch / YouTube / Kick", f"{shares['Twitch']:.1f}% / {shares['YouTube']:.1f}% / {shares['Kick']:.1f}%", "Streams Charts via Inven Global"),
        ("3", "Total views of the ten most-viewed videos", f"{total:,}", "Sum of Virlo top 10"),
        ("3", "Rockstar's share of those views", f"{rock / total:.1%}", f"{rock:,} / {total:,}"),
        ("3", "Share from outside Rockstar's accounts", f"{1 - rock / total:.1%}", "1 - Rockstar's share"),
        ("4", "Top-10 videos on TikTok", f"{len(tt)}", "Count of TikTok rows"),
        ("4", "Views of those TikTok videos", f"{tt_views:,}", "Sum of TikTok rows"),
        ("4", "TikTok videos in the top 10 posted by Rockstar", f"{tt_rock}", "Count of Rockstar TikTok rows"),
        ("4", "Biggest TikTok video (@gta_6.2026)", f"{tt_top:,}", "Largest TikTok row"),
        ("5", "UK searches on launch day vs a normal day", f"{launch_s / normal:.1f}x", f"{launch_s:,} / {normal:,} (source's normal-day estimate)"),
    ] + [("5", f"UK monthly searches - {k}", f"{v:,}", "Sum of tagged search terms ('gta 6' itself excluded)") for k, v in by_intent.items()] + [
        ("6", "Digital share of game units, 13 Nov", f"{dig[0] / (box[0] + dig[0]):.1%}", f"{dig[0]} / ({box[0]} + {dig[0]})"),
        ("6", "Digital share of game units, launch day", f"{dig[-1] / (box[-1] + dig[-1]):.1%}", f"{dig[-1]} / ({box[-1]} + {dig[-1]})"),
        ("6", "Xbox gift cards vs game copies, launch day", f"{xbox / (box[-1] + dig[-1]):.1f}x", f"{xbox:,} / {box[-1] + dig[-1]}"),
    ] + [("6", f"Gift card lift - {g['gift_card']}", f"{g['lift']:.1f}x", "Launch-day units / 1-10 Nov daily average") for g in gifts]
    with open(CLEAN / "derived_metrics.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["slide", "metric", "value", "how_calculated"])
        w.writerows(derived)

    gcol = lambda g: BLUE if g.startswith("GTA") else GREY
    stream_rows = [("GTA VI (first 2 days only)", two_day)] + [
        (b["game"].replace(" (Closed Beta)", " beta"), float(b["hours_watched"])) for b in sbench
        if b["game"] in ("VALORANT (Closed Beta)", "Elden Ring", "Diablo IV", "Hogwarts Legacy", "Cyberpunk 2077")]
    intent_col = {"When can I play?": BLUE, "Buying & platform": ORANGE, "Game content": AQUA}
    term_rows = [t for t in terms if t["intent"] != "Head term"][:8]
    search_labels = [("Launch" if s["launch_day"] == "yes" else s["date"][8:] + " Nov") + ("*" if s["partial_day"] == "yes" else "") for s in search]
    owner = lambda t: BLUE if t.startswith("Rockstar") else ORANGE if t.startswith("Fan") else GREY
    charts = {
        "streaming": hbar([dict(label=l, value=v, color=gcol(l), value_label=f"{v / 1e6:.1f}M hrs") for l, v in stream_rows], label_w=230,
                          legend=[("GTA VI", BLUE), ("Full first week of other launches", GREY)], aria="Livestream hours watched"),
        "videos": hbar([dict(label=f"{v['creator']} · {v['platform']}", value=int(v["views"]), color=owner(v["owner_type"]), value_label=f"{int(v['views']) / 1e6:.1f}M",
                             tip=f"{v['creator']} ({v['platform']}, {v['posted']}): {int(v['views']):,} views · {v['owner_type']}") for v in vids],
                       label_w=230, bar_h=22, gap=9, legend=[("Fan / creator", ORANGE), ("Rockstar (official)", BLUE), ("Publisher", GREY)],
                       aria="Ten most-viewed GTA VI videos"),
        "tiktok_videos": hbar([dict(label=v["creator"], value=int(v["views"]), color=owner(v["owner_type"]), value_label=f"{int(v['views']) / 1e6:.1f}M",
                                    tip=f"{v['creator']} ({v['posted']}): {int(v['views']):,} views · {v['owner_type']}") for v in tt],
                              label_w=170, legend=[("Fan / creator", ORANGE), ("Publisher", GREY)], aria="TikTok videos in the top ten"),
        "search_daily": vbar(search_labels, [int(s["searches_est"]) for s in search], highlight=search_labels.index("Launch"),
                             aria="Estimated daily UK searches", note="*Friday counted to 14:00 only"),
        "search_terms": hbar([dict(label=t["term"], value=int(t["monthly_uk_searches"]), color=intent_col[t["intent"]], value_label=fmt(t["monthly_uk_searches"]),
                                   tip=f"{t['term']}: {int(t['monthly_uk_searches']):,} · {t['intent']}") for t in term_rows],
                             label_w=180, bar_h=20, gap=8, legend=list(intent_col.items()), aria="Top UK search terms by intent"),
        "shop": line2([r["date"][8:] + " Nov" for r in shop], box, dig, "Code-in-box", "Digital code", aria="TikTok Shop daily units by format"),
        "gifts": hbar([dict(label=g["gift_card"], value=g["lift"], color=BLUE if g["lift"] >= 1 else GREY, value_label=f"{g['lift']:.1f}x",
                            tip=f"{g['gift_card']}: {int(g['units_nov19']):,} on launch day vs {g['avg_daily_units_nov1_10']}/day")
                       for g in sorted(gifts, key=lambda g: -g["lift"])], label_w=170, aria="Launch-day gift card lift"),
    }
    tokens = {
        "TWO_DAY": f"{two_day / 1e6:.1f}M", "TWO_DAY_X": f"{two_day / next_best:.1f}", "PEAK": f"{int(peak / 1e4) / 100:.2f}M",
        "REVEAL_PEAK": fmt(reveal), "REVEAL_X": f"{peak / reveal:.0f}", "TOP3": f"{top3 / day1:.0%}", "REST": f"{1 - top3 / day1:.0%}",
        "TWITCH": f"{shares['Twitch']:.0f}", "YOUTUBE": f"{shares['YouTube']:.0f}", "KICK": f"{shares['Kick']:.0f}",
        "TOP10_TOTAL": fmt(total), "ROCKSTAR_SHARE": f"{rock / total:.0%}", "OUTSIDE": f"{1 - rock / total:.0%}",
        "TT_N": str(len(tt)), "TT_VIEWS": fmt(tt_views), "TT_TOP": fmt(tt_top),
        "SEARCH_X": f"{launch_s / normal:.0f}", "BUY_SEARCH": fmt(by_intent["Buying & platform"]),
        "DIG_FIRST": f"{dig[0] / (box[0] + dig[0]):.0%}", "DIG_LAUNCH": f"{dig[-1] / (box[-1] + dig[-1]):.0%}",
        "XBOX_X": f"{xbox / (box[-1] + dig[-1]):.0f}",
    }
    page = (TPL / "index.tpl.html").read_text(encoding="utf-8")
    for k, v in charts.items():
        page = page.replace("{{chart:" + k + "}}", v)
    for k, v in tokens.items():
        page = page.replace("{{" + k + "}}", v)
    assert "{{" not in page, page[page.index("{{"):page.index("{{") + 40]
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    for row in derived:
        print(f"slide {row[0]}  {row[1]:52} {row[2]}")


if __name__ == "__main__":
    build()

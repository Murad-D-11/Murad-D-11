"""Draws stats.svg, a chalkboard of my contributions, from my public GitHub graph."""
import datetime as dt
import html
import re
import urllib.request

USER = "Murad-D-11"
FIRST_YEAR = 2023


def year_counts(year):
    url = f"https://github.com/users/{USER}/contributions?from={year}-01-01&to={year}-12-31"
    request = urllib.request.Request(url, headers={"User-Agent": "profile-stats", "X-Requested-With": "XMLHttpRequest"})
    page = urllib.request.urlopen(request, timeout=30).read().decode()
    dates = {}
    for tag in re.findall(r"<td[^>]*data-date=[^>]*>", page):
        dates[re.search(r'\bid="([^"]+)"', tag)[1]] = re.search(r'data-date="([^"]+)"', tag)[1]
    counts = {}
    for cell, text in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>(.*?)</tool-tip>', page, re.S):
        if cell in dates:
            number = re.match(r"\s*([\d,]+) contribution", html.unescape(text))
            counts[dt.date.fromisoformat(dates[cell])] = int(number[1].replace(",", "")) if number else 0
    if not counts:
        raise SystemExit(f"No days found for {year}: GitHub's page may have changed")
    return counts


def streaks(days, today):
    longest = run = 0
    for day in sorted(d for d in days if d <= today):
        run = run + 1 if days[day] else 0
        longest = max(longest, run)
    day = today if days.get(today) else today - dt.timedelta(1)   # today isn't over yet
    current = 0
    while days.get(day):
        current += 1
        day -= dt.timedelta(1)
    return current, longest


def tally(count, x, y):
    """Chalk tally marks, in fives. Past 40 the number beside them does the talking."""
    lines = []
    for i in range(min(count, 40)):
        group, stroke = divmod(i, 5)
        left = x + group * 62
        if stroke < 4:
            px = left + stroke * 11
            lines.append(f"M{px} {y + stroke % 2}l{2 - stroke % 3} 42")
        else:
            lines.append(f"M{left - 8} {y + 32}l50 -22")
    return " ".join(lines)


def draw(days, today):
    current, longest = streaks(days, today)
    total = sum(n for d, n in days.items() if d <= today)
    month = [days.get(today - dt.timedelta(i), 0) for i in range(29, -1, -1)]
    peak = max(month) or 1
    bars = " ".join(
        f"M{62 + i * 25} 262v-{max(2, round(n / peak * 58))}" if n else f"M{59 + i * 25} 261h6"
        for i, n in enumerate(month))
    goose_x = 62 + 29 * 25 - 30
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 310" role="img" aria-label="{total} contributions, current streak {current} days, longest {longest} days">
  <style>
    text {{ font-family: 'Comic Sans MS', 'Chalkboard SE', cursive; fill: #f4f2e9; }}
    .small {{ font-size: 18px; fill: #abb2bf; }}
    .big {{ font-size: 44px; fill: #FFD369; }}
    .chalk {{ fill: none; stroke: #f4f2e9; stroke-width: 3; stroke-linecap: round; stroke-linejoin: round; }}
  </style>
  <rect x="4" y="4" width="852" height="302" rx="14" fill="#23362f" stroke="#a9784f" stroke-width="8"/>
  <text x="36" y="48" font-size="24" transform="rotate(-1 36 48)">days in a row, counted on the board:</text>
  <path class="chalk" d="{tally(current, 46, 68)}"/>
  <text x="36" y="146" class="small">current streak: {current}</text>
  <text x="640" y="72" class="big" text-anchor="middle">{total}</text>
  <text x="640" y="96" class="small" text-anchor="middle">contributions so far</text>
  <text x="640" y="142" class="big" text-anchor="middle">{longest}</text>
  <text x="640" y="166" class="small" text-anchor="middle">longest streak, in days</text>
  <text x="36" y="188" class="small">the last 30 days</text>
  <path class="chalk" style="stroke:#8ecbe0;stroke-width:9" d="{bars}"/>
  <path class="chalk" d="M46 268q200 -4 390 1t378 -2"/>
  <text x="36" y="294" class="small" style="font-size:14px">redrawn daily · last on {today:%B %d, %Y}</text>
  <g transform="translate({goose_x} 140) scale(0.75)">
    <path class="chalk" d="M22 40C16 30 17 20 21 13C24 6 34 5 36 12L46 15L35 18C30 19 27 24 29 30C31 34 36 34 42 33C55 31 64 36 75 30C72 38 70 40 68 42C62 54 44 55 33 51C27 49 24 45 22 40M28 12l1 1M42 40q10 7 20 0M40 54l-2 7l-6 1M52 54l2 7l6 0"/>
  </g>
</svg>
'''


if __name__ == "__main__":
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).date()     # Toronto
    days = {}
    for year in range(FIRST_YEAR, now.year + 1):
        days.update(year_counts(year))
    with open("stats.svg", "w", encoding="utf-8", newline="\n") as file:
        file.write(draw(days, now))
    print("total", sum(n for d, n in days.items() if d <= now), "current/longest", streaks(days, now))

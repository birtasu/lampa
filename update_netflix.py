import csv
import io
import json
import urllib.request
from collections import OrderedDict

TSV_URL = "https://www.netflix.com/tudum/top10/data/all-weeks-countries.tsv"
COUNTRY = "Ukraine"
LIMIT = 30  # Топ-30 за останні тижні (можна змінити на 20 чи 10)

def main():
    req = urllib.request.Request(
        TSV_URL,
        headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        text = resp.read().decode("utf-8")

    reader = csv.DictReader(io.StringIO(text), delimiter="\t")
    rows = [r for r in reader if r.get("country_name") == COUNTRY]

    # Сортуємо від найсвіжішого тижня до старіших, і всередині тижня за рангом (1..10)
    rows.sort(key=lambda r: (r["week"], -int(r["weekly_rank"])), reverse=True)

    tv_shows = OrderedDict()
    movies = OrderedDict()

    for r in rows:
        category = r.get("category", "")
        title = r.get("show_title", "").strip()
        if not title:
            continue

        entry = {
            "title": title,
            "week": r.get("week", ""),
            "rank": int(r.get("weekly_rank", 0)),
            "weeks_in_top10": int(r.get("cumulative_weeks_in_top_10", 1))
        }

        if category == "TV" and title not in tv_shows and len(tv_shows) < LIMIT:
            tv_shows[title] = entry
        elif category == "Films" and title not in movies and len(movies) < LIMIT:
            movies[title] = entry

        if len(tv_shows) >= LIMIT and len(movies) >= LIMIT:
            break

    latest_week = rows[0]["week"] if rows else ""
    output = {
        "updated_week": latest_week,
        "country": COUNTRY,
        "tv": list(tv_shows.values()),
        "movies": list(movies.values())
    }

    with open("netflix_ua.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"OK! Week: {latest_week}, TV: {len(output['tv'])}, Movies: {len(output['movies'])}")

if __name__ == "__main__":
    main()

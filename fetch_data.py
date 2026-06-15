import json
import time
import random
import pandas as pd
from pathlib import Path
from scholarly import scholarly, ProxyGenerator

# ==========================================
# SCRAPER API KEY
# ==========================================
SCRAPER_API_KEY = "YOUR_API_KEY"

DATA_FILE = Path(__file__).parent / "scholar_data.json"
EXCEL_FILE = Path(__file__).parent / "faculty_metrics.xlsx"

# ==========================================
# LOAD EXISTING DATA
# ==========================================
if DATA_FILE.exists():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        all_data = json.load(f)

    all_data = {
        k: v
        for k, v in all_data.items()
        if not v.get("error")
    }

    print(
        f"Resuming — {len(all_data)} faculty already successfully fetched."
    )
else:
    all_data = {}

# ==========================================
# LOAD EXCEL
# ==========================================
df = pd.read_excel(EXCEL_FILE)

# ==========================================
# DEMO MODE - ONLY 2 FACULTY
# ==========================================
demo_names = [
    "Swapnil Sonawane",
    "Dr. Sanjeev Dwivedi"
]

df = df[df["Name"].isin(demo_names)]

print(f"Demo Mode Active")
print(f"Faculty selected: {len(df)}")

# ==========================================
# PROXY SETUP
# ==========================================
try:
    pg = ProxyGenerator()

    success = pg.ScraperAPI(SCRAPER_API_KEY)

    print(f"Proxy Connected: {success}")

    scholarly.use_proxy(pg)

    print("✅ ScraperAPI proxy active\n")

except Exception as e:
    print(f"❌ Proxy setup error: {e}")
    exit()

# ==========================================
# SAVE FUNCTION
# ==========================================
def save():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(
            all_data,
            f,
            indent=2,
            ensure_ascii=False
        )

# ==========================================
# FETCH AUTHOR
# ==========================================
def fetch_author(scholar_id, name):

    author = scholarly.search_author_id(scholar_id)

    author = scholarly.fill(
        author,
        sections=[
            "basics",
            "indices",
            "counts",
            "publications"
        ]
    )

    pubs = []

    for pub in author.get("publications", []):

        bib = pub.get("bib", {})

        pubs.append({
            "title": bib.get("title", "Untitled"),
            "year": bib.get("pub_year", "N/A"),
            "journal": bib.get(
                "venue",
                bib.get("journal", "Unknown")
            ),
            "citations": pub.get(
                "num_citations",
                0
            ),
            "abstract": bib.get(
                "abstract",
                ""
            ),
            "url": pub.get(
                "pub_url",
                ""
            )
        })

    pubs.sort(
        key=lambda x: str(x["year"]),
        reverse=True
    )

    return {
        "name": author.get(
            "name",
            name
        ),
        "affiliation": author.get(
            "affiliation",
            "VIT"
        ),
        "interests": author.get(
            "interests",
            []
        ),
        "cited_by": author.get(
            "citedby",
            0
        ),
        "cited_by_5y": author.get(
            "citedby5y",
            0
        ),
        "hindex": author.get(
            "hindex",
            0
        ),
        "hindex5y": author.get(
            "hindex5y",
            0
        ),
        "i10index": author.get(
            "i10index",
            0
        ),
        "i10index5y": author.get(
            "i10index5y",
            0
        ),
        "publications": pubs,
        "scholar_id": scholar_id
    }

# ==========================================
# FETCH LOOP
# ==========================================
print("🚀 Starting fetch...\n")

fetched_this_run = 0

for i, row in df.iterrows():

    name = row["Name"]

    scholar_id = str(
        row["Scholar ID"]
    ).strip()

    if scholar_id in (
        "Not Found",
        "nan"
    ):
        print(
            f"⚠️ Skipping {name} — no Scholar ID"
        )
        continue

    if scholar_id in all_data:
        print(
            f"✅ Already done: {name}"
        )
        continue

    print(
        f"🔍 Fetching: {name}"
    )

    try:

        result = fetch_author(
            scholar_id,
            name
        )

        all_data[scholar_id] = result

        fetched_this_run += 1

        print(
            f"✅ {len(result['publications'])} papers, "
            f"{result['cited_by']} citations"
        )

        save()

    except Exception as e:

        print(
            f"❌ Failed: {repr(e)}"
        )

        all_data[scholar_id] = {
            "name": name,
            "error": True,
            "scholar_id": scholar_id
        }

        save()

    time.sleep(
        random.uniform(5, 10)
    )

# ==========================================
# SUMMARY
# ==========================================
ok = sum(
    1
    for v in all_data.values()
    if not v.get("error")
)

err = sum(
    1
    for v in all_data.values()
    if v.get("error")
)

print("\n================================")
print(f"Fetched this run : {fetched_this_run}")
print(f"Successful       : {ok}")
print(f"Errors           : {err}")
print("================================")

print("\nNow run:")
print("python app.py")
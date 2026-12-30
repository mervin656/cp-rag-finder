import json
import requests
from pathlib import Path

API_URL = "https://codeforces.com/api/problemset.problems"
OUTPUT_PATH = Path("data/problems_metadata.jsonl")

def load_existing_ids():
    if not OUTPUT_PATH.exists():
        return set()
    ids = set()
    with OUTPUT_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                ids.add(json.loads(line)["id"])
    return ids

def sync_new_problems(min_rating=800, max_rating=3500):
    existing_ids = load_existing_ids()
    print(f"Loaded {len(existing_ids)} existing problems.")

    resp = requests.get(API_URL, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    if data.get("status") != "OK":
        raise RuntimeError(f"Codeforces API error: {data}")

    new_problems = []
    for p in data["result"]["problems"]:
        rating = p.get("rating")
        tags = p.get("tags", [])
        cid = p.get("contestId")
        idx = p.get("index")
        if rating is None or not tags or cid is None or idx is None:
            continue

        pid = f"{cid}{idx}"
        if min_rating <= rating <= max_rating and pid not in existing_ids:
            new_problems.append({
                "id": pid,
                "contest_id": cid,
                "index": idx,
                "name": p["name"],
                "rating": rating,
                "tags": tags,
                "url": f"https://codeforces.com/problemset/problem/{cid}/{idx}"
            })

    if not new_problems:
        print("No new problems found. Dataset is up to date.")
        return

    new_problems.sort(key=lambda x: (x["contest_id"], x["index"]))
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("a", encoding="utf-8") as f:
        for item in new_problems:
            f.write(json.dumps(item) + "\n")

    print(f"Appended {len(new_problems)} new problems to {OUTPUT_PATH}.")

if __name__ == "__main__":
    sync_new_problems()
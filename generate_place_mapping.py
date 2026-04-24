"""One-time script to generate place → state, district mapping using Groq LLM.

Saves progress incrementally so it can resume after rate limits.

Usage:
    python generate_place_mapping.py
"""

from __future__ import annotations

import csv
import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq, RateLimitError, APIStatusError, APIConnectionError

load_dotenv()

BATCH_SIZE = 20
OUTPUT_PATH = Path("Data/ingres/place_mapping.csv")
PROGRESS_PATH = Path("Data/ingres/place_mapping_progress.json")
DATA_DIR = Path("Data/ingres")
MODEL = "llama-3.1-8b-instant"  # Higher token limits than 70b


def get_unique_places() -> list[str]:
    """Extract unique place names from all CSV files."""
    places = set()
    for csv_file in sorted(DATA_DIR.glob("groundwater_*.csv")):
        with open(csv_file) as f:
            reader = csv.DictReader(f)
            for row in reader:
                places.add(row["place"].strip())
    return sorted(places)


def load_progress() -> dict[str, dict]:
    """Load previously mapped places from progress file."""
    if PROGRESS_PATH.exists():
        with open(PROGRESS_PATH) as f:
            return json.load(f)
    return {}


def save_progress(mappings: dict[str, dict]) -> None:
    """Save current progress to JSON."""
    PROGRESS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(PROGRESS_PATH, "w") as f:
        json.dump(mappings, f)


def map_places_batch(client: Groq, places: list[str]) -> list[dict]:
    """Use Groq LLM to map a batch of place names to state and district."""
    places_str = ", ".join(places)

    prompt = f"""Map Indian blocks to state,district. JSON array only: [{{"p":"name","s":"State","d":"District"}}]
{places_str}"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
        max_tokens=3000,
    )

    text = response.choices[0].message.content.strip()

    # Extract JSON from response
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()

    # Try to find JSON array in text
    start = text.find("[")
    end = text.rfind("]")
    if start >= 0 and end > start:
        text = text[start : end + 1]

    try:
        data = json.loads(text)
        # Normalize short keys to full keys
        normalized = []
        for item in data:
            normalized.append({
                "place": item.get("p", item.get("place", "")).strip(),
                "state": item.get("s", item.get("state", "Unknown")).strip(),
                "district": item.get("d", item.get("district", "Unknown")).strip(),
            })
        return normalized
    except json.JSONDecodeError:
        print(f"  WARNING: JSON parse failed, skipping batch")
        return []


def main():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY not found in .env")

    client = Groq(api_key=api_key)
    places = get_unique_places()
    print(f"Found {len(places)} unique places to map")

    # Load previous progress
    all_mappings = load_progress()
    if all_mappings:
        print(f"Resuming from {len(all_mappings)} previously mapped places")

    # Find remaining places
    remaining = [p for p in places if p.strip().lower() not in all_mappings]
    print(f"Remaining: {len(remaining)} places")

    if not remaining:
        print("All places already mapped!")
    else:
        total_batches = (len(remaining) + BATCH_SIZE - 1) // BATCH_SIZE

        for i in range(0, len(remaining), BATCH_SIZE):
            batch = remaining[i : i + BATCH_SIZE]
            batch_num = i // BATCH_SIZE + 1
            print(f"  Batch {batch_num}/{total_batches} ({len(batch)} places)...")

            retries = 0
            while retries < 3:
                try:
                    results = map_places_batch(client, batch)
                    if results:
                        break
                except (RateLimitError, APIStatusError, APIConnectionError) as e:
                    msg = str(e)
                    if "tokens per day" in msg or "TPD" in msg:
                        print(f"\n⚠️  Daily token limit reached at batch {batch_num}/{total_batches}")
                        print(f"  Progress saved: {len(all_mappings)} places mapped")
                        print(f"  Run again tomorrow to continue.")
                        save_progress(all_mappings)
                        _write_csv(places, all_mappings)
                        return
                    # Per-minute limit — wait and retry
                    print(f"  Rate limited, waiting 60s...")
                    time.sleep(60)
                    results = []
                retries += 1
                if not results:
                    time.sleep(3)

            for r in results:
                place = r.get("place", "").strip().lower()
                if place:
                    all_mappings[place] = {
                        "place": r.get("place", "").strip(),
                        "state": r.get("state", "Unknown").strip(),
                        "district": r.get("district", "Unknown").strip(),
                    }

            # Save progress every 10 batches
            if batch_num % 10 == 0:
                save_progress(all_mappings)
                print(f"  (saved progress: {len(all_mappings)} places)")

            time.sleep(2)

    save_progress(all_mappings)
    _write_csv(places, all_mappings)

    mapped = sum(1 for p in places if p.strip().lower() in all_mappings and all_mappings[p.strip().lower()].get("state") != "Unknown")
    print(f"\nDone! Wrote {len(places)} rows to {OUTPUT_PATH}")
    print(f"  Mapped: {mapped}, Unknown: {len(places) - mapped}")


def _write_csv(places: list[str], all_mappings: dict[str, dict]) -> None:
    """Write final CSV."""
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["place", "district", "state"])
        writer.writeheader()
        for p in places:
            key = p.strip().lower()
            mapping = all_mappings.get(key, {})
            writer.writerow({
                "place": p,
                "district": mapping.get("district", "Unknown"),
                "state": mapping.get("state", "Unknown"),
            })


if __name__ == "__main__":
    main()

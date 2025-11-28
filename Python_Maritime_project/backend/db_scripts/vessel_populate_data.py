import requests
import sqlite3
import csv
import io
import json
from datetime import datetime

DB_NAME = "maritime.db"

WIKIDATA_SPARQL_URL = "https://query.wikidata.org/sparql"
WIKIDATA_QUERY = """
SELECT ?ship ?shipLabel ?imo ?mmsi ?flagLabel ?shipTypeLabel ?ownerLabel WHERE {
  ?ship wdt:P458 ?imo.   # IMO number
  OPTIONAL { ?ship wdt:P587 ?mmsi. }        # MMSI
  OPTIONAL { ?ship wdt:P17 ?flag. }         # Flag / Country
  OPTIONAL { ?ship wdt:P31 ?shipType. }     # Vessel type
  OPTIONAL { ?ship wdt:P127 ?owner. }       # Operator/Owner
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
LIMIT 500
"""

def fetch_wikidata_vessels():
    print("Fetching vessel registry from Wikidata...")
    headers = {"Accept": "application/sparql-results+json"}
    response = requests.get(
        WIKIDATA_SPARQL_URL,
        params={"query": WIKIDATA_QUERY},
        headers=headers,
        timeout=30
    )
    data = response.json()

    vessels = []
    for item in data["results"]["bindings"]:
        vessels.append({
            "imo": item.get("imo", {}).get("value"),
            "mmsi": item.get("mmsi", {}).get("value"),
            "name": item.get("shipLabel", {}).get("value"),
            "type": item.get("shipTypeLabel", {}).get("value"),
            "flag": item.get("flagLabel", {}).get("value"),
            "operator": item.get("ownerLabel", {}).get("value")
        })
    return vessels

GFW_SAMPLE_AIS_URL = (
    "https://globalfishingwatch.org/api/public/sample-vessel-positions.csv"
)

def fetch_gfw_positions():
    print("Fetching AIS positions from Global Fishing Watch...")
    response = requests.get(GFW_SAMPLE_AIS_URL, timeout=60)
    response.raise_for_status()

    text = response.text
    positions = {}

    reader = csv.DictReader(io.StringIO(text))
    for row in reader:
        imo = row.get("imo") or None
        mmsi = row.get("mmsi") or None

        # Prefer IMO → MMSI as secondary key
        key = imo if imo else mmsi
        if key:
            positions[key] = {
                "lat": row.get("lat"),
                "lon": row.get("lon"),
                "timestamp": row.get("timestamp")
            }

    return positions



def merge_vessel_data(registry, positions):
    print("Merging Wikidata registry with AIS positions...")
    merged = []

    for vessel in registry:
        key = vessel["imo"] or vessel["mmsi"]
        pos = positions.get(key, {})

        merged.append({
            "imo": vessel["imo"],
            "name": vessel["name"],
            "type": vessel["type"],
            "flag": vessel["flag"],
            "cargo_type": vessel["type"],    # fallback (no cargo_type in wikidata)
            "operator": vessel["operator"],
            "lat": pos.get("lat"),
            "lon": pos.get("lon"),
            "timestamp": pos.get("timestamp")
        })

    return merged



def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS vessels (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        imo_number TEXT,
        name TEXT NOT NULL,
        type TEXT,
        flag TEXT,
        cargo_type TEXT,
        operator TEXT,
        last_position_lat REAL,
        last_position_lon REAL,
        last_update TEXT
    );
    """)
    conn.commit()
    return conn, cur


def insert_vessels(records, conn, cur):
    print("Inserting into SQLite...")
    for v in records:
        cur.execute("""
            INSERT INTO vessels (
                imo_number,
                name,
                type,
                flag,
                cargo_type,
                operator,
                last_position_lat,
                last_position_lon,
                last_update
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            v["imo"],
            v["name"],
            v["type"],
            v["flag"],
            v["cargo_type"],
            v["operator"],
            v["lat"],
            v["lon"],
            v["timestamp"]
        ))
    conn.commit()
    print("Data inserted successfully.")



if __name__ == "__main__":
    registry = fetch_wikidata_vessels()
    positions = fetch_gfw_positions()
    merged = merge_vessel_data(registry, positions)

    conn, cur = init_db()
    insert_vessels(merged, conn, cur)
    conn.close()

    print("\nDone! ✔ Vessels table has been populated.")

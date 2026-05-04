"""
Download OSM data for Hokkaido using Overpass API
Categories: hospital, supermarket, mosque, shrine, bus_stop
"""
import urllib.request
import urllib.parse
import json
import os
import time

bbox = "42.636,140.565,44.218,143.627"
data_dir = r"c:\QGIS_Hokkaido\Data"

queries = {
    "hospital": f'[out:json][timeout:90];(node["amenity"="hospital"]({bbox});way["amenity"="hospital"]({bbox}););out center;',
    "supermarket": f'[out:json][timeout:90];(node["shop"="supermarket"]({bbox});way["shop"="supermarket"]({bbox}););out center;',
    "mosque": f'[out:json][timeout:90];(node["amenity"="place_of_worship"]["religion"="muslim"]({bbox});way["amenity"="place_of_worship"]["religion"="muslim"]({bbox}););out center;',
    "shrine": f'[out:json][timeout:90];(node["amenity"="place_of_worship"]["religion"="shinto"]({bbox});way["amenity"="place_of_worship"]["religion"="shinto"]({bbox}););out center;',
    "bus_stop": f'[out:json][timeout:90];node["highway"="bus_stop"]({bbox});out 500;',
}

def overpass_to_geojson(elements, category):
    features = []
    for el in elements:
        lat = el.get("lat") or (el.get("center") or {}).get("lat")
        lon = el.get("lon") or (el.get("center") or {}).get("lon")
        if not lat or not lon:
            continue
        tags = el.get("tags", {})
        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [lon, lat]
            },
            "properties": {
                "osm_id": el.get("id"),
                "osm_type": el.get("type"),
                "name": tags.get("name"),
                "name_en": tags.get("name:en"),
                "amenity": category,
                "capacity": tags.get("capacity") or tags.get("beds"),
                "operator": tags.get("operator"),
                "opening_hours": tags.get("opening_hours"),
            }
        }
        features.append(feature)
    return {"type": "FeatureCollection", "features": features}

overpass_url = "https://overpass-api.de/api/interpreter"

for category, query in queries.items():
    print(f"[{category}] Fetching from Overpass API...")
    encoded = urllib.parse.urlencode({"data": query}).encode("utf-8")
    req = urllib.request.Request(overpass_url, data=encoded, method="POST")
    req.add_header("User-Agent", "QGIS_Hokkaido_WebGIS/1.0")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            geojson = overpass_to_geojson(result.get("elements", []), category)
            out_path = os.path.join(data_dir, f"{category}.geojson")
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(geojson, f, ensure_ascii=False)
            print(f"  -> OK: {len(geojson['features'])} features saved to {out_path}")
    except Exception as e:
        print(f"  -> ERROR: {e}")
    # small delay to be nice to the API
    time.sleep(2)

print("\nDone! All files saved to Data/ folder.")

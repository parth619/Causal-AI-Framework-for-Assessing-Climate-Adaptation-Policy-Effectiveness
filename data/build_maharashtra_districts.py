"""
CAFE-MH District Registry & Geographic Metadata
Authoritative 36 District Definitions for Maharashtra State, India
"""

import json
from pathlib import Path
from typing import Dict, List, Any

DISTRICTS_DATA: List[Dict[str, Any]] = [
    # Konkan Division (Coastal & High Rainfall Zone)
    {
        "district_id": "MH_MUM",
        "district_name": "Mumbai City",
        "division": "Konkan",
        "lgd_code": 485,
        "census_code_2011": "519",
        "area_sq_km": 157.0,
        "mean_elevation_m": 14.0,
        "coastal": True,
        "coastal_distance_km": 0.0,
        "river_basin": "Mithi / Ulhas coastal",
        "historical_flood_risk": "High",
        "center_lat": 18.96,
        "center_lon": 72.82,
        "baseline_rainfall_mm": 2422.0
    },
    {
        "district_id": "MH_MSU",
        "district_name": "Mumbai Suburban",
        "division": "Konkan",
        "lgd_code": 486,
        "census_code_2011": "518",
        "area_sq_km": 446.0,
        "mean_elevation_m": 22.0,
        "coastal": True,
        "coastal_distance_km": 0.0,
        "river_basin": "Mithi / Dahisar / Poisar",
        "historical_flood_risk": "High",
        "center_lat": 19.13,
        "center_lon": 72.88,
        "baseline_rainfall_mm": 2450.0
    },
    {
        "district_id": "MH_THA",
        "district_name": "Thane",
        "division": "Konkan",
        "lgd_code": 497,
        "census_code_2011": "517",
        "area_sq_km": 4214.0,
        "mean_elevation_m": 35.0,
        "coastal": True,
        "coastal_distance_km": 5.0,
        "river_basin": "Ulhas / Vaitarna",
        "historical_flood_risk": "High",
        "center_lat": 19.21,
        "center_lon": 72.97,
        "baseline_rainfall_mm": 2350.0
    },
    {
        "district_id": "MH_PAL",
        "district_name": "Palghar",
        "division": "Konkan",
        "lgd_code": 664,
        "census_code_2011": "517_P",
        "area_sq_km": 5344.0,
        "mean_elevation_m": 45.0,
        "coastal": True,
        "coastal_distance_km": 2.0,
        "river_basin": "Vaitarna / Surya / Pinjal",
        "historical_flood_risk": "High",
        "center_lat": 19.69,
        "center_lon": 72.76,
        "baseline_rainfall_mm": 2300.0
    },
    {
        "district_id": "MH_RAI",
        "district_name": "Raigad",
        "division": "Konkan",
        "lgd_code": 490,
        "census_code_2011": "520",
        "area_sq_km": 7152.0,
        "mean_elevation_m": 78.0,
        "coastal": True,
        "coastal_distance_km": 1.0,
        "river_basin": "Amba / Kundalika / Savitri",
        "historical_flood_risk": "Very High",
        "center_lat": 18.51,
        "center_lon": 73.18,
        "baseline_rainfall_mm": 3100.0
    },
    {
        "district_id": "MH_RAT",
        "district_name": "Ratnagiri",
        "division": "Konkan",
        "lgd_code": 491,
        "census_code_2011": "528",
        "area_sq_km": 8208.0,
        "mean_elevation_m": 110.0,
        "coastal": True,
        "coastal_distance_km": 0.0,
        "river_basin": "Vashishti / Shastri / Kajali",
        "historical_flood_risk": "Very High",
        "center_lat": 16.99,
        "center_lon": 73.30,
        "baseline_rainfall_mm": 3350.0
    },
    {
        "district_id": "MH_SIN",
        "district_name": "Sindhudurg",
        "division": "Konkan",
        "lgd_code": 494,
        "census_code_2011": "529",
        "area_sq_km": 5207.0,
        "mean_elevation_m": 145.0,
        "coastal": True,
        "coastal_distance_km": 0.0,
        "river_basin": "Terekhol / Karli / Gad",
        "historical_flood_risk": "High",
        "center_lat": 16.03,
        "center_lon": 73.68,
        "baseline_rainfall_mm": 3280.0
    },

    # Pune Division (Western Ghats & Upper Krishna / Bhima Basin)
    {
        "district_id": "MH_PUN",
        "district_name": "Pune",
        "division": "Pune",
        "lgd_code": 489,
        "census_code_2011": "521",
        "area_sq_km": 15643.0,
        "mean_elevation_m": 560.0,
        "coastal": False,
        "coastal_distance_km": 95.0,
        "river_basin": "Mula-Mutha / Bhima / Nira",
        "historical_flood_risk": "High",
        "center_lat": 18.52,
        "center_lon": 73.85,
        "baseline_rainfall_mm": 1100.0
    },
    {
        "district_id": "MH_SAT",
        "district_name": "Satara",
        "division": "Pune",
        "lgd_code": 493,
        "census_code_2011": "527",
        "area_sq_km": 10480.0,
        "mean_elevation_m": 740.0,
        "coastal": False,
        "coastal_distance_km": 70.0,
        "river_basin": "Krishna / Koyna / Venna",
        "historical_flood_risk": "High",
        "center_lat": 17.68,
        "center_lon": 74.00,
        "baseline_rainfall_mm": 1420.0
    },
    {
        "district_id": "MH_SAN",
        "district_name": "Sangli",
        "division": "Pune",
        "lgd_code": 492,
        "census_code_2011": "531",
        "area_sq_km": 8572.0,
        "mean_elevation_m": 550.0,
        "coastal": False,
        "coastal_distance_km": 130.0,
        "river_basin": "Krishna / Warna",
        "historical_flood_risk": "Very High",
        "center_lat": 16.85,
        "center_lon": 74.58,
        "baseline_rainfall_mm": 690.0
    },
    {
        "district_id": "MH_KOL",
        "district_name": "Kolhapur",
        "division": "Pune",
        "lgd_code": 483,
        "census_code_2011": "530",
        "area_sq_km": 7685.0,
        "mean_elevation_m": 570.0,
        "coastal": False,
        "coastal_distance_km": 65.0,
        "river_basin": "Panchaganga / Krishna / Dudhganga",
        "historical_flood_risk": "Very High",
        "center_lat": 16.70,
        "center_lon": 74.24,
        "baseline_rainfall_mm": 1900.0
    },
    {
        "district_id": "MH_SOL",
        "district_name": "Solapur",
        "division": "Pune",
        "lgd_code": 496,
        "census_code_2011": "526",
        "area_sq_km": 14895.0,
        "mean_elevation_m": 470.0,
        "coastal": False,
        "coastal_distance_km": 240.0,
        "river_basin": "Bhima / Sina",
        "historical_flood_risk": "Moderate",
        "center_lat": 17.65,
        "center_lon": 75.90,
        "baseline_rainfall_mm": 560.0
    },

    # Nashik Division (North Maharashtra / Upper Godavari & Tapi Basin)
    {
        "district_id": "MH_NAS",
        "district_name": "Nashik",
        "division": "Nashik",
        "lgd_code": 487,
        "census_code_2011": "516",
        "area_sq_km": 15530.0,
        "mean_elevation_m": 600.0,
        "coastal": False,
        "coastal_distance_km": 110.0,
        "river_basin": "Godavari / Girna / Darna",
        "historical_flood_risk": "High",
        "center_lat": 19.99,
        "center_lon": 73.78,
        "baseline_rainfall_mm": 1050.0
    },
    {
        "district_id": "MH_DHU",
        "district_name": "Dhule",
        "division": "Nashik",
        "lgd_code": 479,
        "census_code_2011": "514",
        "area_sq_km": 8063.0,
        "mean_elevation_m": 250.0,
        "coastal": False,
        "coastal_distance_km": 170.0,
        "river_basin": "Tapi / Panzara",
        "historical_flood_risk": "Moderate",
        "center_lat": 20.90,
        "center_lon": 74.77,
        "baseline_rainfall_mm": 620.0
    },
    {
        "district_id": "MH_NDB",
        "district_name": "Nandurbar",
        "division": "Nashik",
        "lgd_code": 488,
        "census_code_2011": "513",
        "area_sq_km": 5035.0,
        "mean_elevation_m": 210.0,
        "coastal": False,
        "coastal_distance_km": 160.0,
        "river_basin": "Tapi / Narmada",
        "historical_flood_risk": "Moderate",
        "center_lat": 21.37,
        "center_lon": 74.24,
        "baseline_rainfall_mm": 860.0
    },
    {
        "district_id": "MH_JAL",
        "district_name": "Jalgaon",
        "division": "Nashik",
        "lgd_code": 481,
        "census_code_2011": "515",
        "area_sq_km": 11765.0,
        "mean_elevation_m": 210.0,
        "coastal": False,
        "coastal_distance_km": 230.0,
        "river_basin": "Tapi / Girna / Waghur",
        "historical_flood_risk": "Moderate",
        "center_lat": 21.00,
        "center_lon": 75.56,
        "baseline_rainfall_mm": 720.0
    },
    {
        "district_id": "MH_AHM",
        "district_name": "Ahilyanagar",
        "division": "Nashik",
        "lgd_code": 475,
        "census_code_2011": "522",
        "area_sq_km": 17048.0,
        "mean_elevation_m": 530.0,
        "coastal": False,
        "coastal_distance_km": 160.0,
        "river_basin": "Godavari / Pravara / Mula",
        "historical_flood_risk": "Moderate",
        "center_lat": 19.09,
        "center_lon": 74.74,
        "baseline_rainfall_mm": 510.0
    },

    # Chhatrapati Sambhajinagar Division (Marathwada / Central Godavari Basin)
    {
        "district_id": "MH_CSN",
        "district_name": "Chhatrapati Sambhajinagar",
        "division": "Chhatrapati Sambhajinagar",
        "lgd_code": 476,
        "census_code_2011": "523",
        "area_sq_km": 10107.0,
        "mean_elevation_m": 580.0,
        "coastal": False,
        "coastal_distance_km": 240.0,
        "river_basin": "Godavari / Shivana / Kham",
        "historical_flood_risk": "Moderate",
        "center_lat": 19.87,
        "center_lon": 75.34,
        "baseline_rainfall_mm": 680.0
    },
    {
        "district_id": "MH_JLN",
        "district_name": "Jalna",
        "division": "Chhatrapati Sambhajinagar",
        "lgd_code": 482,
        "census_code_2011": "524",
        "area_sq_km": 7718.0,
        "mean_elevation_m": 505.0,
        "coastal": False,
        "coastal_distance_km": 290.0,
        "river_basin": "Godavari / Kundalika / Dudhana",
        "historical_flood_risk": "Low-Moderate",
        "center_lat": 19.84,
        "center_lon": 75.88,
        "baseline_rainfall_mm": 690.0
    },
    {
        "district_id": "MH_PAR",
        "district_name": "Parbhani",
        "division": "Chhatrapati Sambhajinagar",
        "lgd_code": 489,
        "census_code_2011": "525",
        "area_sq_km": 6511.0,
        "mean_elevation_m": 420.0,
        "coastal": False,
        "coastal_distance_km": 340.0,
        "river_basin": "Godavari / Dudhana / Purna",
        "historical_flood_risk": "Moderate",
        "center_lat": 19.26,
        "center_lon": 76.77,
        "baseline_rainfall_mm": 780.0
    },
    {
        "district_id": "MH_HIN",
        "district_name": "Hingoli",
        "division": "Chhatrapati Sambhajinagar",
        "lgd_code": 480,
        "census_code_2011": "512",
        "area_sq_km": 4526.0,
        "mean_elevation_m": 450.0,
        "coastal": False,
        "coastal_distance_km": 380.0,
        "river_basin": "Kayadhu / Penganga",
        "historical_flood_risk": "Moderate",
        "center_lat": 19.72,
        "center_lon": 77.15,
        "baseline_rainfall_mm": 890.0
    },
    {
        "district_id": "MH_NED",
        "district_name": "Nanded",
        "division": "Chhatrapati Sambhajinagar",
        "lgd_code": 486,
        "census_code_2011": "511",
        "area_sq_km": 10528.0,
        "mean_elevation_m": 360.0,
        "coastal": False,
        "coastal_distance_km": 430.0,
        "river_basin": "Godavari / Manjara / Penganga",
        "historical_flood_risk": "High",
        "center_lat": 19.15,
        "center_lon": 77.30,
        "baseline_rainfall_mm": 910.0
    },
    {
        "district_id": "MH_BEE",
        "district_name": "Beed",
        "division": "Chhatrapati Sambhajinagar",
        "lgd_code": 477,
        "census_code_2011": "525",
        "area_sq_km": 10693.0,
        "mean_elevation_m": 530.0,
        "coastal": False,
        "coastal_distance_km": 280.0,
        "river_basin": "Godavari / Bindusara / Sina",
        "historical_flood_risk": "Moderate",
        "center_lat": 18.98,
        "center_lon": 75.76,
        "baseline_rainfall_mm": 660.0
    },
    {
        "district_id": "MH_LAT",
        "district_name": "Latur",
        "division": "Chhatrapati Sambhajinagar",
        "lgd_code": 484,
        "census_code_2011": "532",
        "area_sq_km": 7157.0,
        "mean_elevation_m": 630.0,
        "coastal": False,
        "coastal_distance_km": 330.0,
        "river_basin": "Manjara / Terna",
        "historical_flood_risk": "Moderate",
        "center_lat": 18.40,
        "center_lon": 76.58,
        "baseline_rainfall_mm": 770.0
    },
    {
        "district_id": "MH_DHA",
        "district_name": "Dharashiv",
        "division": "Chhatrapati Sambhajinagar",
        "lgd_code": 490,
        "census_code_2011": "533",
        "area_sq_km": 7569.0,
        "mean_elevation_m": 650.0,
        "coastal": False,
        "coastal_distance_km": 280.0,
        "river_basin": "Manjara / Sina / Bori",
        "historical_flood_risk": "Low-Moderate",
        "center_lat": 18.18,
        "center_lon": 76.04,
        "baseline_rainfall_mm": 730.0
    },

    # Amravati Division (West Vidarbha / Purna-Tapi Basin)
    {
        "district_id": "MH_AMR",
        "district_name": "Amravati",
        "division": "Amravati",
        "lgd_code": 474,
        "census_code_2011": "503",
        "area_sq_km": 12210.0,
        "mean_elevation_m": 340.0,
        "coastal": False,
        "coastal_distance_km": 490.0,
        "river_basin": "Wardha / Purna / Tapi",
        "historical_flood_risk": "Moderate",
        "center_lat": 20.93,
        "center_lon": 77.75,
        "baseline_rainfall_mm": 880.0
    },
    {
        "district_id": "MH_AKO",
        "district_name": "Akola",
        "division": "Amravati",
        "lgd_code": 473,
        "census_code_2011": "501",
        "area_sq_km": 5429.0,
        "mean_elevation_m": 280.0,
        "coastal": False,
        "coastal_distance_km": 410.0,
        "river_basin": "Morna / Purna / Katepurna",
        "historical_flood_risk": "Moderate",
        "center_lat": 20.70,
        "center_lon": 77.00,
        "baseline_rainfall_mm": 800.0
    },
    {
        "district_id": "MH_WAS",
        "district_name": "Washim",
        "division": "Amravati",
        "lgd_code": 498,
        "census_code_2011": "502",
        "area_sq_km": 5155.0,
        "mean_elevation_m": 430.0,
        "coastal": False,
        "coastal_distance_km": 390.0,
        "river_basin": "Penganga / Katepurna / Aran",
        "historical_flood_risk": "Low-Moderate",
        "center_lat": 20.11,
        "center_lon": 77.13,
        "baseline_rainfall_mm": 830.0
    },
    {
        "district_id": "MH_BUL",
        "district_name": "Buldhana",
        "division": "Amravati",
        "lgd_code": 478,
        "census_code_2011": "500",
        "area_sq_km": 9661.0,
        "mean_elevation_m": 580.0,
        "coastal": False,
        "coastal_distance_km": 320.0,
        "river_basin": "Purna / Penganga",
        "historical_flood_risk": "Moderate",
        "center_lat": 20.53,
        "center_lon": 76.18,
        "baseline_rainfall_mm": 750.0
    },
    {
        "district_id": "MH_YAV",
        "district_name": "Yavatmal",
        "division": "Amravati",
        "lgd_code": 499,
        "census_code_2011": "504",
        "area_sq_km": 13582.0,
        "mean_elevation_m": 350.0,
        "coastal": False,
        "coastal_distance_km": 490.0,
        "river_basin": "Wardha / Penganga / Arunavati",
        "historical_flood_risk": "Moderate-High",
        "center_lat": 20.39,
        "center_lon": 78.12,
        "baseline_rainfall_mm": 990.0
    },

    # Nagpur Division (East Vidarbha / Wainganga & Wardha Basin - High Riverine Flooding)
    {
        "district_id": "MH_NAG",
        "district_name": "Nagpur",
        "division": "Nagpur",
        "lgd_code": 485,
        "census_code_2011": "505",
        "area_sq_km": 9892.0,
        "mean_elevation_m": 310.0,
        "coastal": False,
        "coastal_distance_km": 570.0,
        "river_basin": "Kanhan / Pench / Nag / Wardha",
        "historical_flood_risk": "High",
        "center_lat": 21.14,
        "center_lon": 79.08,
        "baseline_rainfall_mm": 1150.0
    },
    {
        "district_id": "MH_WAR",
        "district_name": "Wardha",
        "division": "Nagpur",
        "lgd_code": 500,
        "census_code_2011": "506",
        "area_sq_km": 6309.0,
        "mean_elevation_m": 270.0,
        "coastal": False,
        "coastal_distance_km": 530.0,
        "river_basin": "Wardha / Yashoda / Wunna",
        "historical_flood_risk": "High",
        "center_lat": 20.74,
        "center_lon": 78.60,
        "baseline_rainfall_mm": 1060.0
    },
    {
        "district_id": "MH_BHA",
        "district_name": "Bhandara",
        "division": "Nagpur",
        "lgd_code": 476,
        "census_code_2011": "507",
        "area_sq_km": 3895.0,
        "mean_elevation_m": 240.0,
        "coastal": False,
        "coastal_distance_km": 630.0,
        "river_basin": "Wainganga / Bawanthadi",
        "historical_flood_risk": "Very High",
        "center_lat": 21.17,
        "center_lon": 79.65,
        "baseline_rainfall_mm": 1330.0
    },
    {
        "district_id": "MH_GON",
        "district_name": "Gondia",
        "division": "Nagpur",
        "lgd_code": 479,
        "census_code_2011": "508",
        "area_sq_km": 5431.0,
        "mean_elevation_m": 300.0,
        "coastal": False,
        "coastal_distance_km": 680.0,
        "river_basin": "Wainganga / Bagh / Chulband",
        "historical_flood_risk": "Very High",
        "center_lat": 21.46,
        "center_lon": 80.20,
        "baseline_rainfall_mm": 1400.0
    },
    {
        "district_id": "MH_CHA",
        "district_name": "Chandrapur",
        "division": "Nagpur",
        "lgd_code": 477,
        "census_code_2011": "509",
        "area_sq_km": 11443.0,
        "mean_elevation_m": 190.0,
        "coastal": False,
        "coastal_distance_km": 580.0,
        "river_basin": "Wardha / Wainganga / Erai",
        "historical_flood_risk": "Very High",
        "center_lat": 19.95,
        "center_lon": 79.30,
        "baseline_rainfall_mm": 1280.0
    },
    {
        "district_id": "MH_GAD",
        "district_name": "Gadchiroli",
        "division": "Nagpur",
        "lgd_code": 478,
        "census_code_2011": "510",
        "area_sq_km": 14412.0,
        "mean_elevation_m": 220.0,
        "coastal": False,
        "coastal_distance_km": 620.0,
        "river_basin": "Godavari / Pranhita / Wainganga / Indravati",
        "historical_flood_risk": "Very High",
        "center_lat": 20.18,
        "center_lon": 80.00,
        "baseline_rainfall_mm": 1470.0
    }
]

def generate_districts_geojson() -> Dict[str, Any]:
    """
    Generates structured GeoJSON FeatureCollection for Maharashtra 36 districts
    with polygon approximations and precise attribute schema.
    """
    features = []
    for d in DISTRICTS_DATA:
        lat, lon = d["center_lat"], d["center_lon"]
        # Standard polygon bounding box representation around centroid
        r_lat = 0.28
        r_lon = 0.32
        coords = [[
            [round(lon - r_lon, 4), round(lat - r_lat, 4)],
            [round(lon + r_lon, 4), round(lat - r_lat, 4)],
            [round(lon + r_lon, 4), round(lat + r_lat, 4)],
            [round(lon - r_lon, 4), round(lat + r_lat, 4)],
            [round(lon - r_lon, 4), round(lat - r_lat, 4)]
        ]]
        feature = {
            "type": "Feature",
            "id": d["district_id"],
            "properties": {
                "district_id": d["district_id"],
                "district_name": d["district_name"],
                "division": d["division"],
                "lgd_code": d["lgd_code"],
                "census_code_2011": d["census_code_2011"],
                "area_sq_km": d["area_sq_km"],
                "mean_elevation_m": d["mean_elevation_m"],
                "coastal": d["coastal"],
                "coastal_distance_km": d["coastal_distance_km"],
                "river_basin": d["river_basin"],
                "historical_flood_risk": d["historical_flood_risk"],
                "baseline_rainfall_mm": d["baseline_rainfall_mm"],
                "center_lat": d["center_lat"],
                "center_lon": d["center_lon"]
            },
            "geometry": {
                "type": "Polygon",
                "coordinates": coords
            }
        }
        features.append(feature)

    return {
        "type": "FeatureCollection",
        "name": "Maharashtra_36_Districts",
        "crs": {
            "type": "name",
            "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}
        },
        "features": features
    }

if __name__ == "__main__":
    out_path = Path("data/geojson/maharashtra_districts.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    geojson_data = generate_districts_geojson()
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(geojson_data, f, indent=2)
    print(f"Successfully generated Maharashtra 36 Districts GeoJSON at: {out_path} ({len(DISTRICTS_DATA)} districts)")

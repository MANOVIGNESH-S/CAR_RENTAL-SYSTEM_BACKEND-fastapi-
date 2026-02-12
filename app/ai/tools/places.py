from langchain.tools import tool
from typing import Literal, Optional
import requests
import os


@tool
def get_nearby_places(
    service_type: Literal["mechanic", "fuel", "cafe", "sightseeing", "parks"],
    city: Optional[str] = None,
    lat: Optional[float] = None,
    lng: Optional[float] = None,
) -> str:
    """
    Find nearby places such as mechanics, fuel stations, cafes, sightseeing spots, or parks.

    IMPORTANT RULES:
    - Accurate results REQUIRE a user-provided city OR GPS coordinates.
    - This tool does NOT guess the user's location.
    - If location is missing, the tool will ask the user to provide it.
    """

    if not city and (lat is None or lng is None):
        return (
            "To find nearby places, please provide your city "
            "or share your current location (latitude & longitude)."
        )

    api_key = os.getenv("GEOAPIFY_API_KEY")
    if not api_key:
        return "Server configuration error: Geoapify API key is missing."

    if city:
        geo_url = "https://api.geoapify.com/v1/geocode/search"
        geo_params = {
            "text": city,
            "limit": 1,
            "apiKey": api_key
        }

        geo_res = requests.get(geo_url, params=geo_params, timeout=5).json()
        features = geo_res.get("features", [])

        if not features:
            return f"Could not find location details for '{city}'. Please be more specific."

        lat = features[0]["geometry"]["coordinates"][1]
        lng = features[0]["geometry"]["coordinates"][0]

    category_map = {
        "mechanic": "service.vehicle.repair",
        "fuel": "service.vehicle.fuel",
        "cafe": "catering.cafe",
        "sightseeing": "tourism.attraction,tourism.sights",
        "parks": "leisure.park",
    }

    params = {
        "categories": category_map[service_type],
        "filter": f"circle:{lng},{lat},5000",
        "bias": f"proximity:{lng},{lat}",
        "limit": 5,
        "apiKey": api_key,
    }

    try:
        res = requests.get(
            "https://api.geoapify.com/v2/places",
            params=params,
            timeout=5
        ).json()

        places = []
        for feature in res.get("features", []):
            props = feature.get("properties", {})
            name = props.get("name", "Unnamed")
            address = props.get("address_line2", "Address unavailable")
            places.append(f"{name} — {address}")

        if not places:
            return f"No {service_type} found near the provided location."

        return "\n".join(places)

    except Exception:
        return "Failed to fetch nearby places. Please try again later."

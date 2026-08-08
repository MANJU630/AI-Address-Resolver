import math
import requests

from config import NOMINATIM_BASE_URL, HEADERS


def search_location(query, limit=3):
    params = {
        "q": query,
        "format": "jsonv2",
        "addressdetails": 1,
        "limit": limit
    }

    try:
        response = requests.get(
            NOMINATIM_BASE_URL,
            params=params,
            headers=HEADERS,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, list):
            return []

        return data

    except Exception:
        return []


def valid_coordinates(result):
    try:
        lat = float(result.get("lat"))
        lon = float(result.get("lon"))

        if not math.isfinite(lat) or not math.isfinite(lon):
            return None

        return lat, lon

    except (TypeError, ValueError):
        return None


def build_queries(parsed):

    queries = []

    landmark = parsed.get("landmark", "").strip()
    locality = parsed.get("locality", "").strip()
    city = parsed.get("city", "").strip()
    district = parsed.get("district", "").strip()
    state = parsed.get("state", "").strip()
    pincode = parsed.get("pincode", "").strip()
    street = parsed.get("street", "").strip()
    building = parsed.get("building", "").strip()

    # 1. Full address
    full_parts = []

    for value in [
        parsed.get("house_number", ""),
        building,
        street,
        landmark,
        locality,
        city,
        district,
        state,
        pincode,
        "India"
    ]:
        if value and value.strip():
            full_parts.append(value.strip())

    if full_parts:
        queries.append({
            "query": ", ".join(full_parts),
            "type": "exact"
        })

    # 2. Landmark + city
    if landmark and city:
        queries.append({
            "query": f"{landmark}, {city}, {state}, India",
            "type": "landmark"
        })

    # 3. Locality + city
    if locality and city:
        queries.append({
            "query": f"{locality}, {city}, {state}, India",
            "type": "locality"
        })

    # 4. Locality + district + state
    if locality and district:
        queries.append({
            "query": f"{locality}, {district}, {state}, India",
            "type": "area"
        })

    # 5. City + pincode
    if city and pincode:
        queries.append({
            "query": f"{city}, {pincode}, {state}, India",
            "type": "city_pincode"
        })

    # 6. District + pincode
    if district and pincode:
        queries.append({
            "query": f"{district}, {pincode}, {state}, India",
            "type": "district_pincode"
        })

    # 7. Pincode fallback
    if pincode:
        queries.append({
            "query": f"{pincode}, India",
            "type": "pincode"
        })

    # 8. City + state
    if city and state:
        queries.append({
            "query": f"{city}, {state}, India",
            "type": "city"
        })

    # 9. District + state
    if district and state:
        queries.append({
            "query": f"{district}, {state}, India",
            "type": "district"
        })

    return queries


def geocode_address(parsed):

    queries = build_queries(parsed)

    queries_tried = []

    for item in queries:

        query = item["query"]
        search_type = item["type"]

        if query in queries_tried:
            continue

        queries_tried.append(query)

        results = search_location(query)

        if not results:
            continue

        for result in results:

            coordinates = valid_coordinates(result)

            if coordinates is None:
                continue

            latitude, longitude = coordinates

            return {
                "success": True,
                "latitude": latitude,
                "longitude": longitude,
                "display_name": result.get("display_name", ""),
                "query_used": query,
                "match_type": search_type,
                "queries_tried": queries_tried,
                "importance": float(result.get("importance") or 0)
            }

    return {
        "success": False,
        "latitude": None,
        "longitude": None,
        "display_name": "",
        "query_used": "",
        "match_type": "none",
        "queries_tried": queries_tried,
        "importance": 0,
        "message": "No reliable location could be found."
    }
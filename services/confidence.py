def _is_valid(value):
    return value not in (None, "", "-", "unknown", "Unknown", "null")


def _get_pincode_value(pincode_data):
    if not isinstance(pincode_data, dict):
        return None

    for key in [
        "pincode",
        "pin",
        "pincode_value",
        "code"
    ]:
        if _is_valid(pincode_data.get(key)):
            return str(pincode_data.get(key)).strip()

    return None


def _pincode_verified(pincode_data):
    if not isinstance(pincode_data, dict):
        return False

    for key in [
        "verified",
        "valid",
        "success",
        "is_valid"
    ]:
        value = pincode_data.get(key)

        if isinstance(value, bool):
            return value

    status = str(
        pincode_data.get("status", "")
    ).lower()

    return status in [
        "valid",
        "verified",
        "success",
        "matched"
    ]


def calculate_confidence(parsed, geocode, pincode):

    if not isinstance(parsed, dict):
        parsed = {}

    if not isinstance(geocode, dict):
        geocode = {}

    if not isinstance(pincode, dict):
        pincode = {}

    checks = []

    # -------------------------------------------------
    # 1. ADDRESS PARSING
    # -------------------------------------------------

    address_fields = [
        "house_number",
        "building",
        "street",
        "landmark",
        "locality",
        "city",
        "district",
        "state",
        "pincode"
    ]

    found_fields = [
        field
        for field in address_fields
        if _is_valid(parsed.get(field))
    ]

    parsing_score = 0

    if found_fields:
        parsing_score = min(
            100,
            round(
                len(found_fields) /
                len(address_fields) * 100
            )
        )

    parsing_ok = len(found_fields) >= 3

    checks.append({
        "name": "Address parsing",
        "status": "verified" if parsing_ok else "partial",
        "message": (
            f"{len(found_fields)} address components identified"
        )
    })

    # -------------------------------------------------
    # 2. PINCODE
    # -------------------------------------------------

    pincode_value = (
        parsed.get("pincode")
        or _get_pincode_value(pincode)
    )

    pincode_ok = _pincode_verified(pincode)

    checks.append({
        "name": "Pincode validation",
        "status": "verified" if pincode_ok else "unverified",
        "message": (
            f"Pincode {pincode_value} verified"
            if pincode_ok and pincode_value
            else "Pincode could not be independently verified"
        )
    })

    # -------------------------------------------------
    # 3. GEOCODING
    # -------------------------------------------------

    geocode_ok = (
        geocode.get("success") is True
        and geocode.get("latitude") is not None
        and geocode.get("longitude") is not None
    )

    match_type = geocode.get(
        "match_type",
        "none"
    )

    if geocode_ok:

        if match_type == "exact":
            geo_status = "verified"
            geo_message = "Address location successfully resolved"

        else:
            geo_status = "partial"
            geo_message = (
                f"Location resolved using {match_type} match"
            )

    else:
        geo_status = "unverified"
        geo_message = "Location could not be verified"

    checks.append({
        "name": "Geolocation",
        "status": geo_status,
        "message": geo_message
    })

    # -------------------------------------------------
    # 4. CITY
    # -------------------------------------------------

    city_ok = _is_valid(parsed.get("city"))

    checks.append({
        "name": "City identification",
        "status": "verified" if city_ok else "unverified",
        "message": (
            f"City identified: {parsed.get('city')}"
            if city_ok
            else "City could not be identified"
        )
    })

    # -------------------------------------------------
    # 5. STATE
    # -------------------------------------------------

    state_ok = _is_valid(parsed.get("state"))

    checks.append({
        "name": "State identification",
        "status": "verified" if state_ok else "unverified",
        "message": (
            f"State identified: {parsed.get('state')}"
            if state_ok
            else "State could not be identified"
        )
    })

    # -------------------------------------------------
    # CONFIDENCE SCORE
    # -------------------------------------------------

    score = 0

    # Address structure
    score += parsing_score * 0.25

    # Pincode
    score += 25 if pincode_ok else 0

    # Geolocation
    if geocode_ok:
        if match_type == "exact":
            score += 30
        else:
            score += 20

    # City
    score += 10 if city_ok else 0

    # State
    score += 10 if state_ok else 0

    score = round(
        max(0, min(100, score))
    )

    # -------------------------------------------------
    # CONFIDENCE LEVEL
    # -------------------------------------------------

    if score >= 90:
        level = "Very High"

    elif score >= 75:
        level = "High"

    elif score >= 50:
        level = "Medium"

    else:
        level = "Low"

    # -------------------------------------------------
    # EVIDENCE
    # -------------------------------------------------

    evidence = []

    for check in checks:

        if check["status"] == "verified":

            evidence.append(
                f"✓ {check['message']}"
            )

        elif check["status"] == "partial":

            evidence.append(
                f"⚠ {check['message']}"
            )

        else:

            evidence.append(
                f"✗ {check['message']}"
            )

    # -------------------------------------------------
    # USER RECOMMENDATION
    # -------------------------------------------------

    if score >= 90:

        recommendation = (
            "Address is highly reliable and suitable "
            "for normal location use."
        )

    elif score >= 75:

        recommendation = (
            "Address is mostly reliable, but some "
            "components could not be independently verified."
        )

    elif score >= 50:

        recommendation = (
            "Address is partially resolved. "
            "Additional verification is recommended."
        )

    else:

        recommendation = (
            "Address could not be reliably resolved. "
            "Please provide more location details."
        )

    # -------------------------------------------------
    # FINAL RESULT
    # -------------------------------------------------

    return {
        "score": score,
        "level": level,
        "evidence": evidence,
        "checks": checks,
        "recommendation": recommendation
    }
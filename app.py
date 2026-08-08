from flask import Flask, render_template, request, jsonify
import math

from services.parser import parse_address
from services.geocoder import geocode_address
from services.pincode import verify_pincode
from services.confidence import calculate_confidence

app = Flask(__name__)


def clean_json_data(data):
    """
    Convert NaN and Infinity values into JSON-safe None values.
    """
    if isinstance(data, dict):
        return {
            key: clean_json_data(value)
            for key, value in data.items()
        }

    if isinstance(data, list):
        return [
            clean_json_data(value)
            for value in data
        ]

    if isinstance(data, float):
        if not math.isfinite(data):
            return None

    return data


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/resolve", methods=["POST"])
def resolve():

    try:

        body = request.get_json(silent=True)

        if not body:
            return jsonify({
                "success": False,
                "message": "Invalid request."
            }), 400

        address = str(body.get("address", "")).strip()

        if not address:
            return jsonify({
                "success": False,
                "message": "Address cannot be empty."
            }), 400

        # Agent 1: Address Parser
        parsed = parse_address(address)

        # Agent 2: Multi-level Geocoder
        geocode = geocode_address(parsed)

        # Agent 3: Pincode Validator
        pincode = verify_pincode(parsed)

        # Agent 4: Confidence Engine
        confidence = calculate_confidence(
            parsed,
            geocode,
            pincode
        )

        result = {
            "success": True,
            "original_address": address,
            "parsed_address": parsed,
            "geocode": geocode,
            "pincode_validation": pincode,
            "confidence": confidence
        }

        # IMPORTANT:
        # Remove NaN / Infinity before sending JSON
        result = clean_json_data(result)

        return jsonify(result)

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
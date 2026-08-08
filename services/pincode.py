import pandas as pd
from config import PINCODE_DATA_PATH


class PincodeValidator:

    def __init__(self):

        try:

            self.df = pd.read_csv(PINCODE_DATA_PATH, dtype=str)

            self.df.columns = [
                c.strip().lower().replace(" ", "_")
                for c in self.df.columns
            ]

        except Exception:

            self.df = pd.DataFrame()

    def verify(self, parsed):

        if self.df.empty:

            return {
                "success": False,
                "verified": False,
                "reason": "Pincode database not loaded."
            }

        pin = str(parsed.get("pincode", "")).strip()

        if pin == "":

            return {
                "success": False,
                "verified": False,
                "reason": "No pincode found."
            }

        pin_column = None

        for col in self.df.columns:

            if "pincode" in col or col == "pin":

                pin_column = col
                break

        if pin_column is None:

            return {
                "success": False,
                "verified": False,
                "reason": "Pincode column missing."
            }

        rows = self.df[self.df[pin_column] == pin]

        if rows.empty:

            return {
                "success": True,
                "verified": False,
                "reason": "Pincode not present in database."
            }

        row = rows.iloc[0].to_dict()

        city_match = False
        state_match = False

        city = parsed.get("city", "").lower()
        state = parsed.get("state", "").lower()

        for key, value in row.items():

            value = str(value).lower()

            if city and city in value:
                city_match = True

            if state and state in value:
                state_match = True

        return {

            "success": True,

            "verified": True,

            "city_match": city_match,

            "state_match": state_match,

            "details": row

        }


validator = PincodeValidator()


def verify_pincode(parsed):

    return validator.verify(parsed)
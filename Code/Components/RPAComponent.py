import os
import pandas as pd

class RPAComponent:
    """
    Extracts and transforms address data from an RPA-supplied CSV file.
    Adds the RPA name (from filename) to each row.
    """
    def __init__(self):
        pass

    def extract_raw_addresses(self, csv_path):
        """
        Parses the given CSV and returns a list of dicts with:
        RPA, address, city, state, zip
        """
        rpa_name = os.path.splitext(os.path.basename(csv_path))[0]

        try:
            df = pd.read_csv(csv_path)
        except Exception as e:
            raise ValueError(f"Failed to read CSV file: {e}")

        required_columns = ["address", "city", "state", "zip"]
        for col in required_columns:
            if col not in df.columns:
                raise ValueError(f"Missing required column: {col}")

        records = []
        for _, row in df.iterrows():
            records.append({
                "RPA": rpa_name,
                "address": row["address"],
                "city": row["city"],
                "state": row["state"],
                "zip": row["zip"]
            })

        return records

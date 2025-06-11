from Components.GoogleComponent import GoogleAPIComponent

class ETLTransformer:
    """
    Extracts and transforms raw address data using Google Geocoding API.
    """
    def __init__(self):
        self.google = GoogleAPIComponent()

    def transform_addresses(self, raw_entries):
        """
        Takes a list of dicts with keys: address, city, state, zip
        Returns list of dicts with standardized fields and lat/lng.
        """
        results = []
        for entry in raw_entries:
            address = entry.get("address")
            city = entry.get("city")
            state = entry.get("state")
            zip_code = entry.get("zip")

            if not all([address, city, state, zip_code]):
                print(f"[ETLTransformer] Skipping incomplete entry: {entry}")
                continue

            geo = self.google.normalize_address(address, city, state, zip_code)
            if geo:
                results.append({
                    "address": geo["formatted_address"],
                    "city": city, 
                    "state": state,
                    "zip": zip_code,
                    "latitude": geo["latitude"],
                    "longitude": geo["longitude"]
                })
            else:
                print(f"[ETLTransformer] Failed to normalize: {entry}")

        return results

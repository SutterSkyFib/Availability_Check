import os
import googlemaps
from dotenv import load_dotenv

load_dotenv()

class GoogleAPIComponent:
    """
    Wrapper for interacting with the Google Maps Geocoding API.
    Provides methods for address normalization and reverse geocoding.
    """
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("Missing GOOGLE_API_KEY in environment variables")
        self.client = googlemaps.Client(key=self.api_key)

    def normalize_address(self, address, city, state, zip_code):
        """
        Takes a raw address and returns a standardized address + lat/lng.
        """
        full_address = f"{address}, {city}, {state} {zip_code}"
        try:
            results = self.client.geocode(full_address)
            if results:
                result = results[0]
                location = result['geometry']['location']
                return {
                    "formatted_address": result['formatted_address'],
                    "latitude": location['lat'],
                    "longitude": location['lng']
                }
            else:
                return None
        except Exception as e:
            print(f"[GoogleAPIComponent] Geocoding failed for '{full_address}': {e}")
            return None

    def reverse_geocode(self, lat, lng):
        """
        Returns address info for a given latitude and longitude.
        """
        try:
            results = self.client.reverse_geocode((lat, lng))
            if results:
                return results[0]['formatted_address']
            return None
        except Exception as e:
            print(f"[GoogleAPIComponent] Reverse geocoding failed for ({lat}, {lng}): {e}")
            return None

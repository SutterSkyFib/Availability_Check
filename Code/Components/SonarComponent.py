import os
import requests
from dotenv import load_dotenv

load_dotenv()

class SonarAPIComponent:
    """
    Handles interaction with the Sonar GraphQL API.
    """
    def __init__(self):
        self.base_url = os.getenv("SONAR_API_URL")  
        self.token = os.getenv("SONAR_API_KEY")   
        if not self.base_url or not self.token:
            raise ValueError("Missing SONAR_API_URL or SONAR_API_KEY in environment.")
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }

    def get_active_accounts_with_addresses(self):
        query = """
            query activeAccounts($paginator: PaginatorInput!) {
                accounts(account_type_id: 1, paginator: $paginator) {
                    entities {
                        addresses {
                            entities {
                                serviceable
                                line1
                                city
                                subdivision
                                zip
                            }
                        }
                    }
                }
            }
        """
        page = 1
        records_per_page = 100
        cleaned_addresses = []

        while True:
            variables = {
                "paginator": {
                    "page": page,
                    "records_per_page": records_per_page
                }
            }

            try:
                response = requests.post(
                    self.base_url + "/api/graphql",
                    headers=self.headers,
                    json={"query": query, "variables": variables}
                )
                response.raise_for_status()
                data = response.json()
                entities = data['data']['accounts']['entities']

                if not entities:
                    break

                for account in entities:
                    for addr in account.get("addresses", {}).get("entities", []):
                        if addr.get("serviceable") is True:
                            cleaned_addresses.append({
                                "address": addr.get("line1"),
                                "city": addr.get("city"),
                                "state": (addr.get("subdivision") or "").split("_")[-1],
                                "zip": addr.get("zip")
                            })

                if len(entities) < records_per_page:
                    break 
                page += 1

            except Exception as e:
                print(f"[SonarAPIComponent] Failed on page {page}: {e}")
                break

        return cleaned_addresses

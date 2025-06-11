import os
from Config.DB import Database
from Model.DBModel import DBModel
from Components.SonarComponent import SonarAPIComponent
from Components.RPAComponent import RPAComponent
from Config.ETL import ETLTransformer


class App:
    def __init__(self):
        self.db_core = Database()
        self.conn = self.db_core.connect()
        self.db_core.create_tables()
        self.model = DBModel(self.conn)
        self.sonar = SonarAPIComponent()
        self.etl = ETLTransformer()
        self.rpa = RPAComponent()

    def process_sonar_accounts(self):
        raw_addresses = self.sonar.get_active_accounts_with_addresses()
        entries_to_transform = []

        for entry in raw_addresses:
            address = entry['address']
            city = entry['city']
            state = entry['state']
            zip_code = entry['zip']

            if not address or not city or not state:
                continue

            if self.model.raw_current_exists(address, city, state):
                continue

            raw_id = self.model.insert_raw_current(address, city, state, zip_code)
            entry['raw_id'] = raw_id
            entries_to_transform.append(entry)

        transformed = self.etl.transform_addresses(entries_to_transform)

        for entry in transformed:
            raw_id = next((e['raw_id'] for e in entries_to_transform
                           if e['address'] == entry['address']
                           and e['city'] == entry['city']
                           and e['state'] == entry['state']), None)

            if raw_id:
                self.model.insert_current(
                    entry["address"],
                    entry["city"],
                    entry["state"],
                    entry["zip"],
                    entry["latitude"],
                    entry["longitude"],
                    raw_id
                )
                print(f"Inserted current customer: {entry['address']}")

    def process_rpa_folder(self):
        folder_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "RPA"))
        all_entries = []

        for file in os.listdir(folder_path):
            if file.endswith(".csv"):
                path = os.path.join(folder_path, file)
                print(f"Processing {file}...")
                try:
                    entries = self.rpa.extract_raw_addresses(path)
                    for row in entries:
                        exists = self.model.raw_fiber_exists(
                            row['address'], row['city'], row['state'], row['zip']
                        )
                        if exists:
                            print(f"Skipping existing raw: {row['address']}")
                            continue

                        raw_id = self.model.insert_raw_fiber_customer(
                            row['RPA'], row['address'], row['city'], row['state'], row['zip']
                        )
                        row['raw_id'] = raw_id
                        all_entries.append(row)
                except Exception as e:
                    print(f"Skipping {file}: {e}")

        if not all_entries:
            print("No new RPA records to process.")
            return

        normalized = self.etl.transform_addresses(all_entries)

        for entry in normalized:
            raw_id = next((e['raw_id'] for e in all_entries
                        if e['address'] == entry['address']
                        and e['city'] == entry['city']
                        and e['state'] == entry['state']), None)

            if raw_id:
                self.model.insert_fiber_customer(
                    entry["address"],
                    entry["city"],
                    entry["state"],
                    entry["zip"],
                    entry["longitude"],
                    entry["latitude"],
                    raw_id
                )
                print(f"Inserted fiber customer: {entry['address']}")


    def run(self):
        self.process_sonar_accounts()
        # self.process_rpa_folder()
        self.conn.commit()

    def close(self):
        self.model.close()
        self.db_core.close()

if __name__ == "__main__":
    app = App()
    try:
        app.run()
    finally:
        app.close()

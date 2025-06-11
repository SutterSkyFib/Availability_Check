class DBModel:
    def __init__(self, conn):
        self.conn = conn
        self.cursor = conn.cursor()

    def raw_current_exists(self, address, city, state):
        self.cursor.execute("""
            SELECT id FROM raw_current_customer
            WHERE address = %s AND city = %s AND state = %s
        """, (address, city, state))
        return self.cursor.fetchone()

    def insert_raw_current(self, address, city, state, zip_code):
        self.cursor.execute("""
            INSERT INTO raw_current_customer (address, city, state, zip)
            VALUES (%s, %s, %s, %s)
            RETURNING id;
        """, (address, city, state, zip_code))
        return self.cursor.fetchone()[0]

    def insert_current(self, address, city, state, zip_code, latitude, longitude, raw_id):
        self.cursor.execute("""
            INSERT INTO current_customer (address, city, state, zip, latitude, longitude, raw_current_customer_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s);
        """, (address, city, state, zip_code, latitude, longitude, raw_id))

    def insert_raw_fiber_customer(self, rpa, address, city, state, zip_code):
        self.cursor.execute("""
            INSERT INTO raw_fiber_customers (RPA, address, city, state, zip)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id;
        """, (rpa, address, city, state, zip_code))
        return self.cursor.fetchone()[0]

    def raw_fiber_exists(self, address, city, state, zip_code):
        self.cursor.execute("""
            SELECT id FROM raw_fiber_customers
            WHERE address = %s AND city = %s AND state = %s AND zip = %s
        """, (address, city, state, zip_code))
        return self.cursor.fetchone()

    def insert_fiber_customer(self, address, city, state, zip_code, longitude, latitude, raw_id):
        self.cursor.execute("""
            INSERT INTO fiber_customers (address, city, state, zip, longitude, latitude, raw_customer_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s);
        """, (address, city, state, zip_code, longitude, latitude, raw_id))

    def close(self):
        self.cursor.close()

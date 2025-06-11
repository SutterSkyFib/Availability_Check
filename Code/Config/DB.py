import psycopg2
from psycopg2 import sql
import os
from dotenv import load_dotenv

load_dotenv()

class Database:
    """
    PostgreSQL database connection and table management.
    """
    def __init__(self):
        self.host = os.getenv("DB_HOST")
        self.port = os.getenv("DB_PORT", 5433)
        self.dbname = os.getenv("DB_NAME")
        self.user = os.getenv("DB_USER")
        self.password = os.getenv("DB_PASSWORD")
        self.connection = None

    def connect(self):
        if self.connection is None or self.connection.closed != 0:
            try:
                self.connection = psycopg2.connect(
                    host=self.host,
                    port=self.port,
                    dbname=self.dbname,
                    user=self.user,
                    password=self.password
                )
                print("Database connection established.")
            except Exception as e:
                print(f"Failed to connect to the database: {e}")
                raise e
        return self.connection

    def close(self):
        if self.connection and self.connection.closed == 0:
            self.connection.close()
            print("Database connection closed.")

    def create_tables(self):
        """
        Creates fiber_customers, current_customer, and preorders tables.
        """
        create_statements = [
        """CREATE EXTENSION IF NOT EXISTS "uuid-ossp";""",
        """
        CREATE TABLE IF NOT EXISTS preorders (
            id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            package_id INTEGER NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS orders (
            id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            package_id INTEGER NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS raw_fiber_customers (
            id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
            RPA TEXT NOT NULL,
            address TEXT NOT NULL,
            city TEXT NOT NULL,
            state TEXT NOT NULL,
            zip INTEGER NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS fiber_customers (
            id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
            address TEXT NOT NULL,
            city TEXT NOT NULL,
            state TEXT NOT NULL,
            zip INTEGER NOT NULL,
            longitude DOUBLE PRECISION NOT NULL,
            latitude DOUBLE PRECISION NOT NULL,
            raw_customer_id UUID REFERENCES raw_fiber_customers(id)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS new_customers (
            id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
            address TEXT NOT NULL,
            city TEXT NOT NULL,
            state TEXT NOT NULL,
            zip INTEGER NOT NULL,
            longitude DOUBLE PRECISION NOT NULL,
            latitude DOUBLE PRECISION NOT NULL,
            order_id UUID REFERENCES preorders(id),
            preorder_id UUID REFERENCES preorders(id),
            raw_customer_id UUID REFERENCES raw_fiber_customers(id)
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS raw_current_customer (
            id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
            address TEXT NOT NULL,
            city TEXT NOT NULL,
            state TEXT NOT NULL,
            zip INTEGER NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS current_customer (
            id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
            address TEXT NOT NULL,
            city TEXT NOT NULL,
            state TEXT NOT NULL,
            zip INTEGER NOT NULL,
            longitude DOUBLE PRECISION NOT NULL,
            latitude DOUBLE PRECISION NOT NULL,
            raw_current_customer_id UUID REFERENCES raw_current_customer(id)
        );
        """
        ]

        conn = self.connect()
        cursor = conn.cursor()
        try:
            for stmt in create_statements:
                cursor.execute(stmt)
            conn.commit()
            print("Tables created or verified successfully.")
        except Exception as e:
            print(f"Failed to create tables: {e}")
            conn.rollback()
        finally:
            cursor.close()
"""
Fetch inflation data from FRED API
This script pulls CPI and PCE data and stores it in SQLite database
"""
import sqlite3
from fredapi import Fred
import pandas as pd
from datetime import datetime, timedelta
import os

# Use the same API key from the previous project
FRED_API_KEY = 'a75b50677551929ff0f62f711fd08b70'

def fetch_fred_data():
    """Fetch CPI and PCE data from FRED"""
    print("Connecting to FRED API...")
    fred = Fred(api_key=FRED_API_KEY)

    # Get 10 years of monthly data
    start_date = (datetime.now() - timedelta(days=365*10)).strftime('%Y-%m-%d')

    print(f"Fetching data from {start_date} to present...")

    # Fetch CPI (Consumer Price Index)
    print("  - Fetching CPI data...")
    cpi_data = fred.get_series('CPIAUCSL', observation_start=start_date)

    # Fetch PCE (Personal Consumption Expenditures)
    print("  - Fetching PCE data...")
    pce_data = fred.get_series('PCEPI', observation_start=start_date)

    return cpi_data, pce_data


def create_database(cpi_data, pce_data):
    """Create SQLite database and store the data"""
    db_path = os.path.join(os.path.dirname(__file__), 'inflation.db')

    print(f"\nCreating database at: {db_path}")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create tables
    print("Creating tables...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cpi_data (
            date TEXT PRIMARY KEY,
            value REAL NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pce_data (
            date TEXT PRIMARY KEY,
            value REAL NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Insert CPI data
    print(f"Inserting {len(cpi_data)} CPI records...")
    for date, value in cpi_data.items():
        cursor.execute(
            'INSERT OR REPLACE INTO cpi_data (date, value) VALUES (?, ?)',
            (date.strftime('%Y-%m-%d'), float(value))
        )

    # Insert PCE data
    print(f"Inserting {len(pce_data)} PCE records...")
    for date, value in pce_data.items():
        cursor.execute(
            'INSERT OR REPLACE INTO pce_data (date, value) VALUES (?, ?)',
            (date.strftime('%Y-%m-%d'), float(value))
        )

    conn.commit()

    # Print summary statistics
    print("\n" + "="*60)
    print("Database Summary:")
    print("="*60)

    cursor.execute('SELECT COUNT(*), MIN(date), MAX(date) FROM cpi_data')
    cpi_count, cpi_min, cpi_max = cursor.fetchone()
    print(f"CPI Data: {cpi_count} records from {cpi_min} to {cpi_max}")

    cursor.execute('SELECT COUNT(*), MIN(date), MAX(date) FROM pce_data')
    pce_count, pce_min, pce_max = cursor.fetchone()
    print(f"PCE Data: {pce_count} records from {pce_min} to {pce_max}")

    print("="*60)

    conn.close()
    print(f"\n✓ Database created successfully!")
    return db_path


def main():
    """Main execution"""
    print("="*60)
    print("FRED Data Fetcher - Inflation Forecasting Tool")
    print("="*60)
    print()

    try:
        # Fetch data from FRED
        cpi_data, pce_data = fetch_fred_data()

        # Create database
        db_path = create_database(cpi_data, pce_data)

        print("\n✓ Data fetch complete!")
        print(f"✓ Database location: {db_path}")

    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == '__main__':
    exit(main())

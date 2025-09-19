"""Simple script for this practice project."""
import os, sqlite3, numpy as np
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(__file__))
DB_PATH = os.path.join(ROOT, "rideshare.db")
DDL_PATH = os.path.join(ROOT, "sql", "ddl.sql")

def run_ddl(conn):
    """Create tables and constraints from sql/ddl.sql."""
    with open(DDL_PATH, "r") as f:
        ddl = f.read()
    conn.executescript(ddl)

def seed_data(conn, days=45, seed=7):
    """
    Insert synthetic data:
      - 10 drivers, 10 cars (1:1 mapping for simplicity)
      - 60 riders
      - ~80–120 trips per day for `days` days
      - payments with tax and small tip distribution
    """
    rng = np.random.default_rng(seed)
    cur = conn.cursor()

    # Drivers
    drivers = [(i, f"Driver {i}", "2024-01-01", float(rng.uniform(3.6, 4.99))) for i in range(1, 11)]
    cur.executemany("INSERT INTO drivers(id,name,start_date,rating) VALUES(?,?,?,?)", drivers)

    # Cars (1 car per driver)
    makes_models = [("Toyota","Corolla"),("Honda","Civic"),("Nissan","Altima"),
                    ("Hyundai","Elantra"),("Kia","Forte")]
    cars = []
    for i in range(1, 11):
        make, model = makes_models[(i-1) % len(makes_models)]
        year = 2017 + (i % 7)
        plate = f"PLT{i:03d}"
        cars.append((i, i, make, model, year, plate))
    cur.executemany("INSERT INTO cars(id,driver_id,make,model,year,plate) VALUES(?,?,?,?,?,?)", cars)

    # Riders
    cities = ["NYC","LA","CHI"]
    riders = [(i, f"Rider {i}", "2024-06-01", rng.choice(cities)) for i in range(1, 61)]
    cur.executemany("INSERT INTO riders(id,name,signup_date,city) VALUES(?,?,?,?)", riders)

    # Trips + Payments
    start = datetime(2025,1,1,6)
    trip_rows, pay_rows = [], []
    tid = 1
    method_choices = ["card","wallet","cash"]

    for day in range(days):
        # variable demand per day
        per_day = int(rng.integers(80, 121))
        for _ in range(per_day):
            st = start + timedelta(days=day, hours=int(rng.integers(0,24)))
            en = st + timedelta(minutes=int(rng.integers(8,35)))
            rider_id = int(rng.integers(1, 61))
            car_id = int(rng.integers(1, 11))
            dist = round(float(rng.uniform(1.5, 18.0)), 2)
            base = round(3.0 + 1.25*dist, 2)
            surge = round(float(rng.choice([1.0,1.0,1.0,1.25,1.5])), 2)
            city = str(rng.choice(cities))

            trip_rows.append((tid, rider_id, car_id, st, en, dist, base, surge, city))

            subtotal = round(base*surge, 2)
            tax = round(subtotal*0.0825, 2)
            tip = round(float(rng.choice([0,0,0,1,2,3,4,5])), 2)
            total = round(subtotal + tax + tip, 2)
            method = str(rng.choice(method_choices))

            pay_rows.append((tid, method, subtotal, tax, tip, total))
            tid += 1

    cur.executemany("""INSERT INTO trips
    (id,rider_id,car_id,start_ts,end_ts,distance_km,base_fare,surge_mult,city)
    VALUES (?,?,?,?,?,?,?,?,?)""", trip_rows)

    cur.executemany("""INSERT INTO payments
    (trip_id,method,subtotal,tax,tip,total)
    VALUES (?,?,?,?,?,?)""", pay_rows)

    conn.commit()

def main():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    run_ddl(conn)
    seed_data(conn)
    conn.close()
    print(f"Created {DB_PATH}")

if __name__ == "__main__":
    main()

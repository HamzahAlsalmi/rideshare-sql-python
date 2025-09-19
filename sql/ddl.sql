-- DDL: Rideshare schema (SQLite)
-- Design notes (for hiring managers):
-- - Fact table: trips (time-grain = trip)
-- - Dimensions: drivers, cars, riders
-- - Payments separated to show 1:1 but decoupled (could model refunds later)
-- - Realistic constraints: plate unique, rating numeric, payment method enum-like check

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS riders (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  signup_date DATE,
  city TEXT
);

CREATE TABLE IF NOT EXISTS drivers (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  start_date DATE,
  rating REAL CHECK (rating >= 0 AND rating <= 5)
);

CREATE TABLE IF NOT EXISTS cars (
  id INTEGER PRIMARY KEY,
  driver_id INTEGER NOT NULL,
  make TEXT,
  model TEXT,
  year INTEGER,
  plate TEXT UNIQUE,
  FOREIGN KEY (driver_id) REFERENCES drivers(id)
);

CREATE TABLE IF NOT EXISTS trips (
  id INTEGER PRIMARY KEY,
  rider_id INTEGER NOT NULL,
  car_id INTEGER NOT NULL,
  start_ts DATETIME NOT NULL,
  end_ts   DATETIME NOT NULL,
  distance_km REAL,
  base_fare REAL,
  surge_mult REAL DEFAULT 1.0,
  city TEXT,
  FOREIGN KEY (rider_id) REFERENCES riders(id),
  FOREIGN KEY (car_id) REFERENCES cars(id)
);

CREATE TABLE IF NOT EXISTS payments (
  id INTEGER PRIMARY KEY,
  trip_id INTEGER NOT NULL,
  method TEXT CHECK (method IN ('card','cash','wallet')),
  subtotal REAL,
  tax REAL,
  tip REAL,
  total REAL,
  FOREIGN KEY (trip_id) REFERENCES trips(id)
);

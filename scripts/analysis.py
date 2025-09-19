"""Simple script for this practice project."""
import os, sqlite3, pandas as pd
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(__file__))
DB_PATH = os.path.join(ROOT, "rideshare.db")
FIG_DIR = os.path.join(ROOT, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

def q(sql: str) -> pd.DataFrame:
    """Run a SQL query and return a pandas DataFrame."""
    with sqlite3.connect(DB_PATH) as con:
        return pd.read_sql_query(sql, con)

def save_chart(df: pd.DataFrame, x: str, y: str, title: str, filename: str, kind="line"):
    """
    Simple chart helper:
    - One plot per figure (clean & readable)
    - No custom colors to keep consistency
    """
    plt.figure()
    if kind == "line":
        plt.plot(df[x], df[y])
    elif kind == "bar":
        plt.bar(df[x], df[y])
    elif kind == "hist":
        plt.hist(df[y])
    else:
        raise ValueError("Unsupported chart kind")
    plt.title(title)
    plt.xlabel(x)
    plt.ylabel(y)
    out = os.path.join(FIG_DIR, filename)
    plt.tight_layout()
    plt.savefig(out, dpi=150)
    plt.close()
    return out

def main():
    # 0) Sanity: Ensure DB exists
    if not os.path.exists(DB_PATH):
        raise SystemExit("rideshare.db not found. Run `python scripts/build_db.py` first.")

    # 1) Demand by hour
    df_hour = q("""
        SELECT strftime('%H', start_ts) AS hour,
               COUNT(*) AS trips,
               SUM(p.total) AS revenue
        FROM trips t
        JOIN payments p ON p.trip_id = t.id
        GROUP BY 1
        ORDER BY 1
    """)
    df_hour.to_csv(os.path.join(FIG_DIR, "demand_by_hour.csv"), index=False)
    save_chart(df_hour, "hour", "trips", "Trips by Hour", "demand_by_hour.png", kind="line")

    # 2) Revenue by city
    df_city = q("""
        SELECT city, ROUND(SUM(p.total), 2) AS revenue
        FROM trips t
        JOIN payments p ON p.trip_id = t.id
        GROUP BY city
        ORDER BY revenue DESC
    """)
    df_city.to_csv(os.path.join(FIG_DIR, "revenue_by_city.csv"), index=False)
    save_chart(df_city, "city", "revenue", "Revenue by City", "revenue_by_city.png", kind="bar")

    # 3) Driver leaderboard
    df_driver = q("""
        SELECT d.id, d.name,
               COUNT(t.id) AS trips,
               ROUND(SUM(p.total), 2) AS total_revenue,
               ROUND(AVG(p.total), 2) AS avg_revenue_per_trip,
               ROUND(AVG(t.distance_km), 2) AS avg_km
        FROM drivers d
        LEFT JOIN cars c  ON c.driver_id = d.id
        LEFT JOIN trips t ON t.car_id = c.id
        LEFT JOIN payments p ON p.trip_id = t.id
        GROUP BY d.id, d.name
        ORDER BY total_revenue DESC
    """)
    df_driver.to_csv(os.path.join(FIG_DIR, "driver_leaderboard.csv"), index=False)
    save_chart(df_driver.head(10), "name", "total_revenue", "Top Drivers by Revenue", "driver_leaderboard.png", kind="bar")

    # 4) Car utilization
    df_car = q("""
        SELECT c.id AS car_id,
               c.make || ' ' || c.model AS car,
               COUNT(t.id) AS trips,
               ROUND(SUM(p.total),2) AS revenue
        FROM cars c
        LEFT JOIN trips t ON t.car_id = c.id
        LEFT JOIN payments p ON p.trip_id = t.id
        GROUP BY c.id
        ORDER BY trips DESC
    """)
    df_car.to_csv(os.path.join(FIG_DIR, "car_utilization.csv"), index=False)
    save_chart(df_car.head(10), "car", "trips", "Top Cars by Trips", "car_utilization.png", kind="bar")

    # 5) Trip distance distribution
    df_dist = q("SELECT distance_km FROM trips")
    df_dist.to_csv(os.path.join(FIG_DIR, "trip_distances.csv"), index=False)
    save_chart(df_dist, x="distance_km", y="distance_km", title="Trip Distance Distribution", filename="trip_distance_hist.png", kind="hist")

    print("Analysis complete. CSVs and figures saved in figures/.")

if __name__ == "__main__":
    main()

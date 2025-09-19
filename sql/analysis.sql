-- Trips per hour (grouped to the start of the hour)
WITH by_hour AS (
  SELECT
    strftime('%Y-%m-%d %H:00', start_ts) AS hour_bucket,
    COUNT(*) AS trips,
    SUM(p.total) AS revenue
  FROM trips t
  JOIN payments p ON p.trip_id = t.id
  GROUP BY 1
)
SELECT * FROM by_hour ORDER BY hour_bucket;


-- Revenue by city
SELECT city, ROUND(SUM(p.total), 2) AS revenue
FROM trips t
JOIN payments p ON p.trip_id = t.id
GROUP BY city
ORDER BY revenue DESC;


-- Driver leaderboard by total revenue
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
ORDER BY total_revenue DESC;


-- Trips and revenue per car
SELECT c.id AS car_id,
       c.make || ' ' || c.model AS car,
       COUNT(t.id) AS trips,
       ROUND(SUM(p.total),2) AS revenue
FROM cars c
LEFT JOIN trips t ON t.car_id = c.id
LEFT JOIN payments p ON p.trip_id = t.id
GROUP BY c.id
ORDER BY trips DESC;


-- Basic trip stats
SELECT
  ROUND(AVG(distance_km),2) AS avg_km,
  ROUND(MIN(distance_km),2) AS min_km,
  ROUND(MAX(distance_km),2) AS max_km,
  ROUND(AVG(p.total),2) AS avg_total_fare
FROM trips t
JOIN payments p ON p.trip_id = t.id;

WITH readings AS (
  SELECT DISTINCT ticket, minute, room FROM detections
), gaps AS (
  SELECT *, minute - lag(minute) OVER (
    PARTITION BY ticket ORDER BY minute, room
  ) AS gap FROM readings
), numbered AS (
  SELECT *, sum(CASE WHEN gap IS NULL OR gap > 30 THEN 1 ELSE 0 END)
    OVER (PARTITION BY ticket ORDER BY minute, room ROWS UNBOUNDED PRECEDING) AS visit
  FROM gaps
)
SELECT ticket, visit, min(minute), max(minute)-min(minute), count(DISTINCT room)
FROM numbered GROUP BY ticket, visit ORDER BY ticket, visit;

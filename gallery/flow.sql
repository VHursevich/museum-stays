-- A room assignment is uncertain when the same ticket hits two rooms at once.
CREATE TEMP VIEW instants AS
SELECT ticket, minute,
       CASE WHEN count(DISTINCT room) = 1 THEN min(room) END AS room
FROM detections GROUP BY ticket, minute;

CREATE TEMP TABLE steps AS
WITH linked AS (
  SELECT ticket, minute, room,
         lag(minute) OVER w AS prior_minute,
         lead(minute) OVER w AS stop,
         lead(room) OVER w AS destination
  FROM instants
  WINDOW w AS (PARTITION BY ticket ORDER BY minute)
)
SELECT *, sum(CASE WHEN prior_minute IS NULL OR minute-prior_minute>gap
                    THEN 1 ELSE 0 END)
              OVER (PARTITION BY ticket ORDER BY minute) AS visit
FROM linked CROSS JOIN config;

-- Assign [minute, stop) to the room recorded at the start of the interval.
CREATE TEMP VIEW spans AS
SELECT ticket,visit,room,minute,stop,destination
FROM steps WHERE room IS NOT NULL AND stop-minute<=gap;

CREATE TEMP TABLE intervals AS
WITH changes AS (
  SELECT room, minute AS t, 1 AS delta FROM spans
  UNION ALL
  SELECT room, stop, -1 FROM spans
), grouped AS (
  SELECT room,t,sum(delta) AS change FROM changes GROUP BY room,t
), sweep AS (
  SELECT room,t,lead(t) OVER w AS until_minute,
         sum(change) OVER w AS people
  FROM grouped
  WINDOW w AS (PARTITION BY room ORDER BY t)
)
SELECT * FROM sweep WHERE until_minute IS NOT NULL AND people>0;

CREATE TEMP VIEW crossings AS
SELECT room, destination, count(*) AS trips
FROM spans WHERE destination IS NOT NULL AND destination<>room
GROUP BY room,destination;

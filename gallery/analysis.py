from pathlib import Path
import csv, sqlite3
from contextlib import closing


def read(stream):
    rows = csv.reader(stream, strict=True)
    if next(rows, None) != ["ticket", "minute", "room"]:
        raise ValueError("expected ticket,minute,room")
    for ticket, minute, room in rows:
        if not ticket.strip() or not room.strip() or int(minute) < 0:
            raise ValueError("invalid detection")
        yield ticket, int(minute), room


def compute(records, gap=30, limit=3):
    if gap < 1 or limit < 1:
        raise ValueError("positive gap and reference limit required")
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        db.executescript("""
   CREATE TABLE config(gap INTEGER);
   CREATE TABLE detections(ticket TEXT,minute INTEGER,room TEXT);
   CREATE INDEX time_index ON detections(ticket,minute,room);
  """)
        db.execute("INSERT INTO config VALUES (?)", (gap,))
        db.executemany("INSERT INTO detections VALUES(?,?,?)", records)
        db.executescript(Path(__file__).with_name("flow.sql").read_text())

        def query(sql, *params):
            return [dict(x) for x in db.execute(sql, params)]

        counts = query("""SELECT count(*) AS instants, count(*)-count(room) AS ambiguous,
   (SELECT count(*) FROM detections)-count(*) AS merged,
   (SELECT count(*) FROM (SELECT DISTINCT ticket,visit FROM steps)) AS visits,
   coalesce(sum(CASE WHEN room IS NULL AND stop-minute<=gap THEN stop-minute ELSE 0 END),0) AS unknown_minutes
   FROM steps""")[0]
        if not counts["instants"]:
            raise ValueError("empty input")
        rooms = query(
            """SELECT r.room,coalesce(max(people),0) AS peak,
    coalesce(sum(people*(until_minute-t)),0) AS visitor_minutes,
    sum(CASE WHEN people>? THEN until_minute-t ELSE 0 END) AS above_limit
    FROM (SELECT DISTINCT room FROM detections) r LEFT JOIN intervals USING(room)
    GROUP BY r.room ORDER BY r.room""",
            limit,
        )
        return dict(
            gap=gap,
            limit=limit,
            **counts,
            rooms=rooms,
            transitions=query(
                "SELECT * FROM crossings ORDER BY trips DESC,room,destination"
            ),
            intervals=query("SELECT * FROM intervals ORDER BY room,t"),
        )

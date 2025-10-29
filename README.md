# Museum stays

The lobby and sculpture gallery each spend one minute above six visitors. The shop spends twenty-two. This is a reconstruction from synthetic ticket detections, so those minutes depend on how long we assume someone stays after the last scan.

![One simulated day. The shop has three periods above six visitors while the exit has no measurable dwell time.](sample/day.svg)

~~~sh
python3 -m gallery sample/day.csv --limit 6 --svg traffic.svg > report.json
~~~

Compare that result with --gap 10. Several long stays will disappear because a silence longer than the gap starts a new visit. The default is thirty minutes, inclusive at exactly thirty.

### Reading the evidence

Each input record is a ticket, integer minute from opening and room. Input order is irrelevant. The query assigns time up to the next reading to the room recorded at the beginning of that interval. Departure and arrival at the same instant count as a handoff. No time is invented after the final observation, which is why the exit stays at zero.

Repeated detections at the same instant collapse. When two different rooms claim the same ticket at the same instant, the following interval is marked unknown. In this example five ambiguous instants leave 81 visitor-minutes unassigned. The JSON includes those totals, room-to-room trips, peak occupancy, time above the limit and the nonempty intervals behind the figure. It omits ticket IDs. Detailed intervals may still identify individuals in a sparse dataset.

[flow.sql](gallery/flow.sql) converts interval starts and stops into signed changes and sweeps them with a running sum. The cost depends on the number of readings, even if the exhibit runs for months. A minute-by-minute implementation serves as a test oracle for 50 randomized traces.

Run `python3 sample/day.py` for the fixture CSV, `python3 check.py` for the original per-ticket SQL exercise, and `python3 -m unittest` for the aggregate checks. Requires Python 3.10+ and SQLite window functions.

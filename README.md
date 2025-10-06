# Museum stays

A visitor can cross several rooms on one ticket. When is a second detection a new visit?

[visits.sql](visits.sql) partitions detections by anonymous ticket, ignores identical readings and starts a fresh visit after **more than** 30 minutes of silence. The output columns are ticket, visit number, arrival, duration in minutes and distinct rooms. All timestamps are integer minutes from the start of the exhibition.

Try changing the lobby reading at minute 42 to 43 in [sample.sql](sample.sql). The change splits a visit even though the number of people stays the same.

Run `python3 check.py` for the SQLite example and regression check.

from random import Random
import csv, sys


def traces():
    rng = Random(5)
    for ticket in range(46):
        t = rng.choice([0, 24, 55, 90, 120]) + rng.randrange(12)
        for room in (
            "Lobby",
            *rng.sample(["Ceramics", "Prints", "Sculpture"], 2),
            "Shop",
            "Exit",
        ):
            yield ticket, t, room
            if room == "Prints" and ticket % 9 == 0:
                yield ticket, t, "Ceramics"
            if room == "Lobby" and ticket % 5 == 0:
                yield ticket, t, room
            t += rng.randrange(3, 8) if room == "Lobby" else rng.randrange(6, 20)


if __name__ == "__main__":
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["ticket", "minute", "room"])
    w.writerows(traces())

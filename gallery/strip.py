from html import escape


def plot(info):
    rooms = info["rooms"]
    height = 120 + len(rooms) * 78
    intervals = info["intervals"]
    first = min((i["t"] for i in intervals), default=0)
    last = max((i["until_minute"] for i in intervals), default=1)
    peak = max(1, max(room["peak"] for room in rooms))

    def x(t):
        return 160 + 610 * (t - first) / (last - first)

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}">',
        '<rect width="100%" height="100%" fill="#fffdf8"/>',
        '<g fill="#282626" font-family="sans-serif" font-size="15">',
        '<text x="20" y="30" font-size="18">Estimated gallery occupancy · minutes from opening</text>',
        '<text x="805" y="60">Peak</text>',
    ]
    for i in range(7):
        minute = first + (last - first) * i / 6
        out.append(f'<path d="M{x(minute):.1f} 65V{height - 40}" stroke="#dedbd6"/>')
        out.append(
            f'<text x="{x(minute):.1f}" y="57" text-anchor="middle">{minute:.1f}</text>'
        )
    for i, row in enumerate(rooms):
        label = row["room"]
        base = 130 + i * 78
        title = label if len(label) <= 15 else label[:14] + "…"
        out.append(
            f'<text x="20" y="{base - 16}">{escape(title)}</text><text x="815" y="{base - 16}">{row["peak"]}</text>'
        )
        out.append(f'<line x1="160" y1="{base}" x2="770" y2="{base}" stroke="#777"/>')
        for span in intervals:
            if span["room"] != label:
                continue
            n = span["people"]
            a, b = span["t"], span["until_minute"]
            color = "#bc4726" if n > info["limit"] else "#386879"
            h = n * 56 / peak
            out.append(
                f'<rect fill="{color}" x="{x(a):.2f}" y="{base - h:.2f}" width="{x(b) - x(a):.2f}" height="{h:.2f}"><title>{escape(label)} · {a}–{b} min · {n} people</title></rect>'
            )
    out.append(
        f'<text x="20" y="{height - 18}" fill="#9c3414">Orange marks intervals above {info["limit"]} visitors.</text></g></svg>'
    )
    return "\n".join(out) + "\n"

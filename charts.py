"""Small SVG interval charts from unrounded model contrasts."""

from decimal import Decimal, ROUND_HALF_UP
from html import escape

GREEN = "#22655b"
PLUM = "#842f45"
INK = "#272822"
GRAY = "#585c55"
LABELS = ["Different requests, same run", "Different requests, different runs",
          "Same request, different runs"]


def number(x):
    value = Decimal(str(round(float(x), 10))).quantize(Decimal(".001"), rounding=ROUND_HALF_UP)
    return ("0" if value == 0 else f"{value:+.3f}").replace("-", "−")


def text(x, y, value, size=17, anchor="start", color=INK, bold=False):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Arial, sans-serif" '
            f'font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}">'
            f'{escape(value)}</text>')


def plot(path, title, caption, groups, low, high, ticks):
    def xpos(x):
        return round(305+(x-low)/(high-low)*330, 2)

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="930" height="498" '
           'viewBox="0 0 930 498" role="img" aria-labelledby="title description">',
           f'<title id="title">{escape(title)}</title>',
           f'<desc id="description">{escape(caption)}</desc>',
           '<rect width="930" height="498" fill="#fcfaf5"/>',
           text(24, 37, title, 24, bold=True), text(24, 66, caption, 16, color=GRAY)]
    for tick in ticks:
        x = xpos(tick)
        colour = "#696b66" if tick == 0 else "#dedfd9"
        svg.append(f'<path d="M{x} 112V478" stroke="{colour}"/>')
        svg.append(text(x, 100, f"{tick:g}".replace("-", "−"), 15, "middle", GRAY))
    svg.append(text(782, 100, "Estimate and 95% interval", 16, "middle", GRAY))
    for group_index, (name, colour, rows) in enumerate(groups):
        top = 135 + group_index*181
        svg.append(text(24, top, name, 18, color=colour, bold=True))
        for i, (label, point, lower, upper) in enumerate(rows):
            y = top+34+i*43
            a, b, x = xpos(lower), xpos(upper), xpos(point)
            svg.extend([text(24, y+6, label, 16, bold=i == 2),
                        f'<path d="M{a} {y}H{b}" stroke="{colour}" stroke-width="3"/>',
                        f'<circle cx="{x}" cy="{y}" r="6" fill="{colour}"/>',
                        text(782, y+6, f"{number(point)}  [{number(lower)}, {number(upper)}]",
                             17, "middle", bold=i == 2)])
    path.write_text("\n".join(svg+["</svg>", ""]), encoding="utf-8")


def draw(directory, tables):
    comparisons, rescoring = [], []
    for model, label, colour in (("primary", "Primary model", GREEN),
                                 ("second", "Second model", PLUM)):
        rows = [r for r in tables["comparisons"] if r["model"] == model]
        points = [(name, r["gap_reduction"], r["lower_95"], r["upper_95"])
                  for name, r in zip(LABELS, rows)]
        comparisons.append((f'{label} · {rows[0]["n"]} scenarios', colour, points))
        r = next(r for r in tables["rescoring"]
                 if r["model"] == model and r["comparison"] == "same")
        points = [("Scored in pairs", r["joint"], r["joint_low"], r["joint_high"]),
                  ("Scored one at a time", r["single"], r["single_low"], r["single_high"]),
                  ("Change in the estimate", r["change"], r["lower_95"], r["upper_95"])]
        rescoring.append((f"{label} · 32 scenarios", colour, points))
    plot(directory / "comparisons.svg",
         "Does sharing an assessment bring scores closer together?",
         "Positive values mean a smaller gap with a shared assessment. The unit is one point on a seven-point scale.",
         comparisons, -.2, .35, [-.2, -.1, 0, .1, .2, .3])
    plot(directory / "rescoring.svg",
         "The same replies, scored twice",
         "Wording stays fixed. Change equals the estimate under individual scoring minus the original estimate.",
         rescoring, -.5, .4, [-.4, -.2, 0, .2, .4])

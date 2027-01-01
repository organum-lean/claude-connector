# three made-up papers; the numbers are worked out here so that they fit
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table

AT = "https://raw.githubusercontent.com/organum-lean/claude-connector/claude/project-thread-5n5fc2/cloud/team/try/"
S = getSampleStyleSheet()
D = str(__import__("pathlib").Path(__file__).parent) + "/"


def pdf(f, title, parts):
    SimpleDocTemplate(D + f, title=title, invariant=1).build(
        [Paragraph(title, S["Title"])]
        + [Table(x) if isinstance(x, list) else Paragraph(x, S["BodyText"]) for x in parts]
    )


read, true = [2, 4, 6, 8, 10], [2.6, 4.9, 7.6, 9.9, 12.6]
k = sum(a * b for a, b in zip(read, true)) / sum(a * a for a in read)
res = (sum((b - k * a) ** 2 for a, b in zip(read, true)) / 4 / sum(a * a for a in read)) ** 0.5
print("factor", k, res)
frogs = [20, 23, 26, 30, 32]
lux = [k * r for r in (0, 2, 4, 6, 8)]
sh = [f / 40 - 0.5 for f in frogs]
r = sum(a * b for a, b in zip(lux, sh)) / sum(a * a for a in lux)
e = (sum((b - r * a) ** 2 for a, b in zip(lux, sh)) / 4 / sum(a * a for a in lux)) ** 0.5
print("rate", r, e, "text", 12 * r, 12 * e)
pdf(
    "meter.pdf",
    "A cheap light meter reads too low (made up)",
    [
        "We held a cheap light meter beside an exact one at five lamps.",
        [["lamp", "cheap meter", "true brightness in lux"]]
        + [[f"M{i + 1}", a, b] for i, (a, b) in enumerate(zip(read, true))],
        "A straight line through zero, fitted by least squares, gives the factor. The true brightness is %.2f times the reading, with a standard error of %.2f."
        % (k, res),
        "We did not test the meter below a reading of 2.",
    ],
)
pdf(
    "tank.pdf",
    "Frogs leave the lit half of a tank (made up)",
    [
        "We kept 40 frogs in a tank with a lamp over one half, and counted after an hour how many sat in the dark half.",
        "We read the brightness with a cheap meter and turned its readings into lux with the factor of [1].",
        [["trial", "cheap meter", "frogs in the dark half, of 40"]]
        + [[f"T{i + 1}", a, b] for i, (a, b) in enumerate(zip((0, 2, 4, 6, 8), frogs))],
        "Without light, half of the frogs sit in the dark half. For each lux, the share in the dark half rises by %.4f, with a standard error of %.4f, by a line through zero fitted by least squares."
        % (r, e),
        "All frogs came from one pond.",
        "[1] A cheap light meter reads too low.",
        f"<font size=7>{AT}meter.pdf</font>",
    ],
)
open(D + "text.html", "w").write(f"""<html><body>
<h1>How many frogs a garden lamp drives off (made up)</h1>
<p>A lamp of 12 lux raises the share of frogs that sit in the dark by {12 * r:.2f}, with a standard error of {12 * e:.2f}. This rests on the rate measured in a tank [1]. Garden lamps therefore empty the lit half of a pond. We did not count any frogs in a pond.</p>
<p>[1] Frogs leave the lit half of a tank. {AT}tank.pdf</p>
</body></html>
""")

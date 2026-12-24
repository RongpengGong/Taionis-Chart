"""Point extraction and inverse axis transforms. Always label recovered values as estimates."""

import math

import numpy as np
from openpyxl import load_workbook
from openpyxl.chart import Reference, ScatterChart, Series
from PIL import Image, ImageOps
from scipy import ndimage
from shared import read, require

from tables import sheet

caption = "图表标定与近似值核对"
options = dict(calibration=None)


def transform(q, axis):
    a, b = axis["pixels"]
    u, v = axis["values"]
    require(a != b and u != v, "Axis endpoints must differ")
    f = (q - a) / (b - a)
    require(axis.get("scale", "linear") in ("linear", "log"), "Unsupported axis")
    if axis.get("scale") == "log":
        require(min(u, v) > 0, "Log endpoints must be positive")
        return math.exp(math.log(u) + f * (math.log(v) - math.log(u)))
    return u + (v - u) * f


def load(src):
    with Image.open(src) as im:
        return ImageOps.exif_transpose(im).convert("RGB")


def inspect(src, a):
    im = load(src)
    info = dict(width=im.width, height=im.height)
    p = dict(
        summary=info,
        series=[],
        x=None,
        y=None,
        warnings=[
            "所有读数均为图像反推近似值，不能代替原始测量。请核对坐标轴标定、图例和点数。"
        ],
    )
    if not a.calibration:
        return p
    cal = read(a.calibration)
    p.update(x=cal["x"], y=cal["y"])
    x0, x1 = sorted(map(int, p["x"]["pixels"]))
    y0, y1 = sorted(map(int, p["y"]["pixels"]))
    require(
        0 <= x0 < x1 < im.width and 0 <= y0 < y1 < im.height,
        "Calibration outside image",
    )
    arr = np.array(im.crop((x0, y0, x1 + 1, y1 + 1)), dtype=np.int16)
    for spec in cal["series"]:
        color = spec["color"].lstrip("#").upper()
        rgb = np.array(list(bytes.fromhex(color)))
        require(len(rgb) == 3, "Use a six digit RGB color")
        points = spec.get("pixels")
        if not points:
            mask = np.max(abs(arr - rgb), axis=2) <= spec.get("tolerance", 28)
            if spec.get("opening", 0):
                mask = ndimage.binary_opening(mask, iterations=int(spec["opening"]))
            labels, n = ndimage.label(mask)
            points = []
            for j, box in enumerate(ndimage.find_objects(labels), 1):
                y, x = box
                part = labels[box] == j
                if (
                    not spec.get("min_area", 8)
                    <= part.sum()
                    <= spec.get("max_area", 2000)
                ):
                    continue
                cy, cx = ndimage.center_of_mass(part)
                points.append(
                    [round(x0 + x.start + cx, 3), round(y0 + y.start + cy, 3)]
                )
        require(
            points,
            "No isolated points found. Refine color, opening, or provide pixels.",
        )
        p["series"].append(
            dict(
                name=spec["name"],
                color=color,
                pixels=sorted(points),
                join=spec.get("join", False),
            )
        )
    return p


def steps(p):
    return [
        ["序列", s["name"], f"{len(s['pixels'])} 个标记，颜色 #{s['color']}"]
        for s in p["series"]
    ]


def rows(p):
    for series in p["series"]:
        for x, y in series["pixels"]:
            for v, axis in [(x, p["x"]), (y, p["y"])]:
                require(
                    min(axis["pixels"]) <= v <= max(axis["pixels"]),
                    "Data point outside calibrated range",
                )
            yield [
                series["name"],
                transform(x, p["x"]),
                transform(y, p["y"]),
                x,
                y,
                abs(transform(x + 0.5, p["x"]) - transform(x, p["x"])),
                abs(transform(y + 0.5, p["y"]) - transform(y, p["y"])),
            ]


def generate(src, p, path, tick, notes):
    require(
        p["series"] and p["x"] and p["y"],
        "Use --calibration with axis values and marker colors",
    )
    data = list(rows(p))
    require(data and all(s["pixels"] for s in p["series"]), "Empty series")
    wb = sheet(
        [
            "Series",
            "X estimate",
            "Y estimate",
            "Pixel X",
            "Pixel Y",
            "|ΔX| (0.5 px)",
            "|ΔY| (0.5 px)",
        ],
        data,
        [18, 16, 16, 14, 14, 16, 16],
        "Estimates",
    )
    ws = wb.active
    for row in list(ws.rows)[1:]:
        for c in row[1:]:
            c.number_format = "0.0000"
    chart = ScatterChart()
    chart.title = "Digitized estimates"
    chart.x_axis.title = p["x"].get("label", "X")
    chart.y_axis.title = p["y"].get("label", "Y")
    for axis, info in [(chart.x_axis, p["x"]), (chart.y_axis, p["y"])]:
        axis.scaling.min = min(info["values"])
        axis.scaling.max = max(info["values"])
        if info.get("scale") == "log":
            axis.scaling.logBase = 10
        else:
            axis.majorUnit = (axis.scaling.max - axis.scaling.min) / 5
        axis.numFmt = "General"
    chart.x_axis.majorGridlines = None
    start = 2
    for i, s in enumerate(p["series"]):
        tick(i)
        end = start + len(s["pixels"]) - 1
        series = Series(
            Reference(ws, min_col=3, min_row=start, max_row=end),
            Reference(ws, min_col=2, min_row=start, max_row=end),
            title=str(s["name"]),
        )
        series.marker.symbol = "circle"
        series.marker.size = 6
        series.marker.graphicalProperties.solidFill = s["color"]
        series.marker.graphicalProperties.line.solidFill = s["color"]
        if s["join"]:
            series.graphicalProperties.line.solidFill = s["color"]
        else:
            series.graphicalProperties.line.noFill = True
        chart.series.append(series)
        start = end + 1
    chart.width = 20
    chart.height = 11
    ws.page_setup.fitToHeight = 1
    ws.add_chart(chart, f"A{len(data) + 4}")
    wb.save(path)
    im = load(src)
    im.thumbnail((1200, 900))
    im.save(path.parent / "source-001.png")
    return dict(points=len(data), series=len(p["series"]), estimated=True)


def verify(path, p, m):
    ws = load_workbook(path).active
    require(
        len(ws._charts) == 1 and len(ws._charts[0].series) == m["series"],
        "Chart not native",
    )
    require(ws.max_row == m["points"] + 1, "Point count changed")
    for i, row in enumerate(rows(p), 2):
        require(
            all(
                math.isclose(ws.cell(i, j).value, v, rel_tol=1e-11, abs_tol=1e-12)
                for j, v in enumerate(row[1:], 2)
            ),
            "Value mismatch",
        )

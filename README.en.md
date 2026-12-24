<p align="center"><img src="assets/taionis-logo.png" width="100" alt="Taionis 太元"></p>
<h1 align="center">Taionis Chart · 图表数据还原</h1>
<p align="center"><b>Calibrate axes, recover plotted points and create editable Excel charts</b></p>
<p align="center"><a href="README.md">中文</a> · <a href="README.en.md">English</a></p>

![Taionis Chart sample](docs/review.png)

Identify both axes, scale types, units, series colors and legend regions. Require two independently identified coordinate ticks on each axis. Inspect every recovered point and edit the pixel list before export, removing legend markers and duplicates. State the uncertainties. Never call digitized estimates original observations or use them to reconstruct hidden results.

Use a PNG or JPEG with a regular Cartesian plot. Read examples/axes.json in the repository or use this schema. {"x":{"pixels":[100,900],"values":[0,10],"label":"Time"},"y":{"pixels":[600,50],"values":[0,100],"label":"Value"},"series":[{"name":"A","color":"#126778","min_area":8,"max_area":2000,"tolerance":28,"opening":0,"join":false}]}. Pixel coordinates start at the upper left. Endpoints also bound the search rectangle. Set scale to log for positive log axes. For connected curves, grayscale, bars, overlaps or weak contrast supply each series' pixels as [[x,y],...] measured at marker centers or bar tops. Automatic segmentation targets isolated color markers. The two sensitivity columns describe a half-pixel perturbation, not confidence intervals. Check the axis direction and range manually. Supply --calibration axes.json during inspect, or complete the plan from the measured axes before build.

## Installation

Download the [ZIP](https://github.com/RongpengGong/Taionis-Chart/archive/refs/heads/main.zip), extract it and run the installer in the project directory with Python 3.9+. Use `python3 install.py` on macOS or `py -3 install.py` on Windows. Codex is the default target. Append `claude` or `dsh` for another agent. Existing installations are left untouched. Start a new chat and attach your inputs.


> Use $taionis-chart to calibrate axes, recover plotted points and create editable Excel charts.

## Reproduce the example

The demo uses synthetic inputs. Run it in the source checkout using your active Python environment, replacing python3 with py -3 on Windows. Use another output directory on repeated runs. Optional LibreOffice previews cover up to 12 pages. The replay is a local browser view. Check data and sharing permissions before distributing any files. Tested on macOS. Windows launch paths are simulated in tests, pending hardware verification.

```bash
python3 -m pip install -r requirements.txt
python3 run.py doctor
python3 run.py build --input examples/points.png --calibration examples/axes.json --out demo --preview
python3 run.py check --input examples/points.png --out demo
python3 tests/test_workflow.py
```

[SKILL.md](SKILL.md) · [Format](references/format.md) · [Examples](examples/) · [Taionis](https://github.com/RongpengGong)

<p align="center"><img src="assets/taionis-logo.png" width="100" alt="Taionis 太元"></p>
<h1 align="center">Taionis Chart · 图表数据还原</h1>
<p align="center"><b>标定坐标轴，提取图中数据点，生成可编辑 Excel 原生图表</b></p>
<p align="center"><a href="README.md">中文</a> · <a href="README.en.md">English</a></p>

![Taionis Chart sample](docs/review.png)

为线性或对数坐标标定端点，自动识别独立彩色标记，也可手动给出像素点。Excel 文件含原生图表、反推值和像素位置。数值为近似读数，不能代替原始观测。

## 安装与调用

下载 [ZIP 压缩包](https://github.com/RongpengGong/Taionis-Chart/archive/refs/heads/main.zip) 并解压，在项目目录打开终端。需要 Python 3.9 或以上版本。Mac 运行 `python3 install.py`，Windows 运行 `py -3 install.py`。默认安装到 Codex，也可以在命令末尾添加 `claude` 或 `dsh`。已有安装目录不会被覆盖。安装后新开一个对话，附上输入材料。

> 标定这张散点图的坐标轴，提取近似数据并重建 Excel 图表。

## 试跑示例

以下为模拟示例，在源码目录运行。Windows 可将 python3 换成 py -3。重复运行时更换输出目录。安装 LibreOffice 后可以并排预览最多 12 页。复核和进度回放在独立的本地浏览器页面展示，报告可能包含原文。已在 Mac 测试，Windows 启动路径已做模拟测试，待真机验证。

```bash
python3 -m pip install -r requirements.txt
python3 run.py doctor
python3 run.py build --input examples/points.png --calibration examples/axes.json --out demo --preview
python3 run.py check --input examples/points.png --out demo
python3 tests/test_workflow.py
```

[SKILL.md](SKILL.md) · [Format](references/format.md) · [Examples](examples/) · [Taionis](https://github.com/RongpengGong)

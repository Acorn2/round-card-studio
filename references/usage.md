# 圆卡工坊使用指南

[返回首页](../README.md) · [主题与玩法](themes.md) · [画风和设计清单](design.md) · [English instructions](#manual-workflow)

## 交给 AI 助手

- **只想试一次**　用 Codex 打开完整项目，让它阅读 [SKILL.md](../SKILL.md)，再发送需求或参考图。无需安装 Skill。
- **经常使用**　可以把整个项目放在目标工作区的 `.agents/skills/round-card-studio` 目录。在 Codex 新会话里用 `$round-card-studio` 加上需求来调用。
- **只有文字模型**　可以先生成选题、每张卡的正背面内容和绘图提示，再交给能生成透明 PNG 的工具绘制。已有原稿时可直接在本地排版。

完整制作需要能读写文件、生成并查看图片、运行本地脚本的环境。照片变身和涂鸦改编还需要生图工具支持参考图。请先确认你愿意把参考图交给所用的服务。

## 生成双面进化卡

在仓库根目录执行，使用 Python 3.10+ 和 Pillow。安装依赖后，脚本在本地处理图片。生图单独进行，是否收费取决于所用工具。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/studio.py plan examples/erqi/adventure.json work/demo
```

1. 打开 `work/demo/prompts/front-01.txt`，在支持参考图和透明背景的生图工具中生成一张 2×2 宫格，保存到 `work/demo/raw/front-01.png`。示例附成品和清单，原始照片与宫格不入库。
2. 执行 `.venv/bin/python scripts/studio.py build work/demo --fronts-only`，检查 `renders/001/preview-front.png`。用已确认的正面和背面提示生成 `work/demo/raw/back-01.png`，保持相同格位。
3. 执行 `.venv/bin/python scripts/studio.py build work/demo`，在新版本目录查看 `fronts/`、`backs/`、正背预览、`preview-pairs.png` 和 `cards.json`。单面模式只输出正面。脚本不覆盖既有版本。
4. 局部重画时，将一张有透明留白的原稿放进 `work/demo/overrides/back-03.png`。重新运行 build 就只替换 03 的背面。修改底部短标题可指定 `--retitle back-04 --font 字体路径`。

## 生成亲子翻卡

```sh
.venv/bin/python scripts/studio.py plan examples/family/math.json work/math
# 用 work/math/prompts/front-01.txt 生图，保存为 work/math/raw/front-01.png
.venv/bin/python scripts/studio.py build work/math --font "/path/to/chinese-font.ttf"
```

请把字体路径换成本地支持中文的字体。脚本会给题目和答案排版，导出 1024 × 1024 透明单图、正反面对照图和包含玩法的 `cards.json`。换题时修改 `work/math/design.json` 中的 `title`、`answer` 和 `hint`，再运行 build，沿用已有插图。

## 检查结果

只接收透明外部、实心圆内的静态 PNG。多卡每格一枚，顺序固定。脚本无法读懂插画中的文字或自动判断角色是否相同。请看图检查，尤其留意相邻格、像素轮廓和头顶编号。默认按 45 mm、300 DPI 检查原稿有效像素，放大后的尺寸不能证明印刷质量。机械检测和实物打样各有用途。

详见[验收指南](review.md)。运行 `.venv/bin/python -m unittest discover -s tests -v` 可离线检查批次、替换与异常输入。

## 示例文件

[二七冒险小队清单](../examples/erqi/adventure.json) · [正面单图](../examples/erqi/adventure/fronts/) · [背面单图](../examples/erqi/adventure/backs/) · [裁切记录](../examples/erqi/adventure/cards.json) · [亲子示例与清单](../examples/family/README.md)

## Manual workflow

For a single session, open this project in Codex and ask it to follow [SKILL.md](../SKILL.md). To reuse the skill, place the entire project in `.agents/skills/round-card-studio` in your workspace and invoke `$round-card-studio` in a new session.

For manual use, install requirements.txt into a Python 3.10+ environment and run the following from the repository root.

```sh
python scripts/studio.py plan examples/erqi/adventure.json work/demo
# Use the host image tool with prompts/front-01.txt, save raw/front-01.png under work/demo.
python scripts/studio.py build work/demo --fronts-only
# Reference the reviewed fronts with prompts/back-01.txt, save raw/back-01.png.
python scripts/studio.py build work/demo
python -m unittest discover -s tests -v
```

For the family activity mode, plan with `examples/family/math.json` in a fresh project. Supply only the front artwork. Pass `--font /path/to/font.ttf` to every build using a font that supports your text. Change `title`, `answer` and `hint` in the project's design.json to reuse the artwork. The local script typesets both faces and includes the play instructions in cards.json.

Each source is a single disc or a row-major 2×2 sheet with clear transparent gutters and solid interiors. Use `overrides/back-03.png` for a single replacement. Inspect each new edition under `renders`. Scripts report source resolution and geometry issues. Check spelling, pairing and identity visually. No network calls or API keys are needed for local processing.

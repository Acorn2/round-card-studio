# Round Card Studio · AI 圆卡工坊

[English](README.en.md) · [技能入口](SKILL.md) · [创作清单](references/design.md) · [验收指南](references/review.md)

把一张参考图或一句创意变成一套可以翻面的圆卡。Agent 负责策划与生图，本地脚本拆分宫格、修整轮廓、按编号配对，导出 1024 × 1024 透明 PNG。

## 二七的冒险小队

左侧是职业，右侧是进化形态。从火漆信封到机械翅膀，从浇水壶到森林守卫，每对都保留了能认出来的道具。

![二七双面圆卡，四行分别是动漫信使、潮玩潜水员、像素花匠、黑金机械师](examples/erqi/adventure/preview-pairs.png)

[正面单图](examples/erqi/adventure/fronts/) · [背面单图](examples/erqi/adventure/backs/) · [系列清单](examples/erqi/adventure.json) · [裁切记录](examples/erqi/adventure/cards.json) · [彩铅职业系列](examples/erqi/careers.png)

## 试试同一张脸的四种画风

![消防员二七的动漫、潮玩、机甲和像素版本](examples/erqi/styles.png)

## 在 Codex 中使用

把完整仓库放到用户技能目录的 `round-card-studio` 文件夹，或在使用它的项目里放到 `.agents/skills/round-card-studio`。已有同名目录时先检查来源。重新打开会话后附上参考图并输入：

> 用 $round-card-studio 把我家的狗画成四种职业，分别用动漫、潮玩、像素、黑金画风。每张背面都是这个职业升级后的形态。给我单图和左右对照图。

也可以只做画风对比、统一卡背、属性卡或自定义背面。内置 10 种提示预设，可直接写自己的视觉描述。生图需要宿主提供图像工具。没有生图能力时仍可以导出提示，已有透明原稿可以离线加工。

## 手动运行

在仓库根目录执行，使用 Python 3.10+ 和 Pillow。命令不会调用付费接口。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/studio.py plan examples/erqi/adventure.json work/demo
```

1. 打开 `work/demo/prompts/front-01.txt`，在支持参考图和透明背景的生图工具中生成一张 2×2 宫格，保存到 `work/demo/raw/front-01.png`。示例只附成品，原始照片与宫格不入库。
2. 执行 `.venv/bin/python scripts/studio.py build work/demo --fronts-only`，检查 `renders/001/preview-front.png`。用已确认的正面和背面提示生成 `work/demo/raw/back-01.png`，保持相同格位。
3. 执行 `.venv/bin/python scripts/studio.py build work/demo`，在新版本目录查看 `fronts/`、`backs/`、正背预览、`preview-pairs.png` 和 `cards.json`。单面模式只输出正面。脚本不覆盖既有版本。
4. 局部重画时，将一张有透明留白的原稿放进 `work/demo/overrides/back-03.png`。重新运行 build 就只替换 03 的背面。修改底部短标题可指定 `--retitle back-04 --font 字体路径`。

### 验收边界

只接收透明外部、实心圆内的静态 PNG。多卡每格一枚，顺序固定。脚本无法读懂插画中的文字或自动判断角色是否相同。请看图检查，尤其留意相邻格、像素轮廓和头顶编号。默认按 45 mm、300 DPI 检查原稿有效像素，放大后的尺寸不能证明印刷质量。机械检测和实物打样各有用途。

运行 `.venv/bin/python -m unittest discover -s tests -v` 可离线检查批次、替换与异常输入。原创代码和文档使用 [MIT](LICENSE)，示例角色、画作和外部参考的范围见 [说明](THIRD_PARTY_NOTICES.md)。

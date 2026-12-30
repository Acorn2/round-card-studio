# Round Card Studio · AI 圆卡工坊

[English](README.en.md) · [看全部 11 套亲子样卡](examples/family/README.md) · [选题和玩法](references/themes.md) · [Skill 入口](SKILL.md)

孩子喜欢什么，就拿什么做圆卡。用一句话、一张宠物照或一幅涂鸦，做一套能猜词、练口算、接力做家务或翻面变身的双面圆卡。

**每两枚是一张卡，左边是正面，右边是翻面。**

![上排是海洋英语和太空口算，下排是猜成语和亲子家务，每两枚一对](examples/family/overview.png)

## 今晚想玩哪一套？

| 看整套效果 | 怎么玩 | 改成自己的题 |
| --- | --- | --- |
| [海底猜词 · 叠纸](examples/family/sea.png) | 孩子看图说英文，换家长报词找图 | [4 个单词](examples/family/sea.json) |
| [星际口算 · 3D 潮玩](examples/family/math.png) | 先算 8 + 7，再翻面看怎么凑十 | [4 道加法](examples/family/math.json) |
| [成语寻踪 · 国风](examples/family/idioms.png) | 猜画里的成语，家长举个例子 | [4 个故事](examples/family/idioms.json) |
| [家务接力 · 蜡笔](examples/family/home.png) | 孩子擦桌子，翻面轮到家长洗抹布 | [4 组分工](examples/family/home.json) |
| [识字找物 · 羊毛毡](examples/family/words.png) | 看图找实物，翻面认字再组词 | [4 个常用字](examples/family/words.json) |
| [自然观察 · 水彩](examples/family/nature.png) | 不说颜色，描述叶子长什么样 | [4 种叶形](examples/family/nature.json) |
| [诗句接龙 · 绢本](examples/family/poetry.png) | 看图接下一句，换家长找景物 | [4 首唐诗](examples/family/poetry.json) |
| [侦探推理 · 漫画](examples/family/detective.png) | 根据帽子和道具找出搭档 | [4 种组合](examples/family/detective.json) |
| [情绪表达 · 彩铅](examples/family/feelings.png) | 猜二七的心情，说说理由 | [4 个情境](examples/family/feelings.json) |
| [故事接力 · 毛绒玩偶](examples/family/story.png) | 孩子开头，翻面出现意外，家长续讲 | [4 次奇遇](examples/family/story.json) |
| [家庭约定 · 日常动画](examples/family/promise.png) | 写完作业去拍卡，双方各读一面 | [4 项约定](examples/family/promise.json) |

## 一张原图，能做出什么？

### 照片变身 · 二七的四种心情

![二七的原始红衣照和四张彩铅心情卡](examples/family/photo-to-cards.png)

用二七的照片和已有角色插画作参考，保留红背心和白鼻梁。孩子看到窗前的二七，会怎么安慰它？[翻到背面看看](examples/family/feelings.png)

### 儿童涂鸦 · 独牙怪的四次奇遇

![AI 模拟的蜡笔涂鸦与参考它生成的四张故事卡](examples/family/doodle-to-cards.png)

左图是 **AI 模拟儿童涂鸦**。这只小怪兽变成毛绒玩偶后，大小眼、歪门牙和红靴还在。孩子说「它捡到了钥匙」，一翻面，门先开口了。[试试故事接力](examples/family/story.png)

**主题、画风和翻面方式可以分开选。** 同样是恐龙，可以用孩子画的那只做主角，画成像素风，背面让它进化。也可以保留这只恐龙，在正面出一道口算题，翻面讲解。

> 孩子喜欢恐龙，刚学凑十法。用他的涂鸦做 4 张圆卡，保留那颗歪歪的牙。正面出 20 以内的加法，背面写答案和拆法。再告诉我俩怎么玩。

## 二七的冒险小队

左侧是职业，右侧是进化形态。从火漆信封到机械翅膀，从浇水壶到森林守卫，每对都保留了能认出来的道具。

![二七双面圆卡，四行分别是动漫信使、潮玩潜水员、像素花匠、黑金机械师](examples/erqi/adventure/preview-pairs.png)

[正面单图](examples/erqi/adventure/fronts/) · [背面单图](examples/erqi/adventure/backs/) · [系列清单](examples/erqi/adventure.json) · [裁切记录](examples/erqi/adventure/cards.json) · [彩铅职业系列](examples/erqi/careers.png)

## 试试同一张脸的四种画风

![消防员二七的动漫、潮玩、机甲和像素版本](examples/erqi/styles.png)

## 在 Codex 中使用

无需安装 Skill 也能试用。打开仓库，让有生图能力的 Agent 阅读 [SKILL.md](SKILL.md)，再发上面的需求。想做二七那样的职业卡，可以附上宠物照，试试这句话。

> 按 SKILL.md 把我家的狗画成四种职业，分别用动漫、潮玩、像素、黑金画风。每张背面都是这个职业升级后的形态。给我单图和左右对照图。

要作为 Skill 使用时，可将完整仓库放在目标项目的 `.agents/skills/round-card-studio`，新会话中用 `$round-card-studio` 调用。

支持仅正面、统一卡背、进化、属性、自定义背面和亲子翻卡。内置 12 种画风，也可自定义。[清单说明](references/design.md) 介绍了版式和材质。生图需要宿主提供图像工具。没有生图能力时仍可以导出提示，已有透明原稿可以离线加工。

## 手动运行

在仓库根目录执行，使用 Python 3.10+ 和 Pillow。命令不会调用付费接口。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/studio.py plan examples/erqi/adventure.json work/demo
```

1. 打开 `work/demo/prompts/front-01.txt`，在支持参考图和透明背景的生图工具中生成一张 2×2 宫格，保存到 `work/demo/raw/front-01.png`。示例附成品和清单，原始照片与宫格不入库。
2. 执行 `.venv/bin/python scripts/studio.py build work/demo --fronts-only`，检查 `renders/001/preview-front.png`。用已确认的正面和背面提示生成 `work/demo/raw/back-01.png`，保持相同格位。
3. 执行 `.venv/bin/python scripts/studio.py build work/demo`，在新版本目录查看 `fronts/`、`backs/`、正背预览、`preview-pairs.png` 和 `cards.json`。单面模式只输出正面。脚本不覆盖既有版本。
4. 局部重画时，将一张有透明留白的原稿放进 `work/demo/overrides/back-03.png`。重新运行 build 就只替换 03 的背面。修改底部短标题可指定 `--retitle back-04 --font 字体路径`。

### 亲子翻卡只需生成正面

```sh
.venv/bin/python scripts/studio.py plan examples/family/math.json work/math
# 用 work/math/prompts/front-01.txt 生图，保存为 work/math/raw/front-01.png
.venv/bin/python scripts/studio.py build work/math --font "/path/to/chinese-font.ttf"
```

请把字体路径换成本地支持中文的字体。脚本会给题目和答案排版，导出 1024 × 1024 透明单图、正反面对照图和包含玩法的 `cards.json`。换题时修改 `work/math/design.json` 中的 `title`、`answer` 和 `hint`，再运行 build，沿用已有插图。

### 验收边界

只接收透明外部、实心圆内的静态 PNG。多卡每格一枚，顺序固定。脚本无法读懂插画中的文字或自动判断角色是否相同。请看图检查，尤其留意相邻格、像素轮廓和头顶编号。默认按 45 mm、300 DPI 检查原稿有效像素，放大后的尺寸不能证明印刷质量。机械检测和实物打样各有用途。

详见[验收指南](references/review.md)。运行 `.venv/bin/python -m unittest discover -s tests -v` 可离线检查批次、替换与异常输入。原创代码和文档使用 [MIT](LICENSE)，示例角色、画作和外部参考的范围见 [说明](THIRD_PARTY_NOTICES.md)。

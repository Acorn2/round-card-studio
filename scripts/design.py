"""Deterministic card identities and per-sheet briefs for the host image tool."""

import json
import math
import re
from pathlib import Path

STYLES = {
    "paper": "叠纸剧场，手剪纸边与纤维，纸层间有细腻阴影，饱和撞色",
    "crayon": "蜡笔绘本，油画棒颗粒与柔和纸纹，明亮日光，温暖大色块",
    "anime": "热血动漫；锐利墨线，赛璐璐色块，强透视动作，速度线与闪电切面边框",
    "toy": "3D 潮玩；软胶玩具微缩场景，柔光箱，实体模型接缝，圆润亮面塑料框，拒绝平面描边",
    "mecha": "机甲黑金；黑钛装甲，金属倒角与金色精雕，细致液压结构，电影级轮廓光与机械齿框",
    "pixel": "16-bit 像素复古；大颗粒阶梯轮廓，有限色板，像素字牌和像素边框，禁止平滑渐变",
    "pencil": "彩铅手绘；深色手绘毛发线条，细腻纸纹，水粉色块，温暖明亮，金边珐琅纹章",
    "chibi": "Q 版萌系；柔和造型，糖果配色，糖珠和星星圆框，清澈眼神",
    "ink": "国潮神话；青绿矿物色，工笔勾线，留白，祥云与鎏金回纹圆框",
    "comic": "美式漫画；粗黑墨线，网点阴影，强对比原色，爆炸形内饰",
    "fantasy": "奇幻魔法；透明水晶，流动星辉，冷暖魔法光，宝石藤蔓环",
    "realistic": "写实幻想；精细毛皮，浅景深，空气透视，金属浮雕与自然纹理边缘",
}
MODES = ("front", "shared", "evolution", "custom", "attributes", "flip")


def required(obj, *fields):
    for field in fields:
        if (
            not isinstance(obj, dict)
            or not isinstance(obj.get(field), str)
            or not obj[field].strip()
        ):
            raise ValueError(f"缺少非空文本字段 {field}")


def read_design(path):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    required(d, "series", "identity", "mode")
    if d["mode"] not in MODES or d.get("layout", "art") not in ("art", "label"):
        raise ValueError("不支持的 mode 或 layout")
    if type(d.get("batch", 4)) is not int or d.get("batch", 4) not in (1, 4):
        raise ValueError("batch 应为 1 或 4")
    mm = d.get("diameter_mm", 45)
    if type(mm) not in (int, float) or not 1 <= mm <= 500:
        raise ValueError("diameter_mm 超出范围")
    if not isinstance(d.get("cards"), list) or not d["cards"]:
        raise ValueError("cards 不能为空")
    for key in ("theme", "play", "style"):
        if key in d:
            required(d, key)
    if d["mode"] == "flip":
        required(d, "theme", "play")
        if "layout" in d:
            raise ValueError("flip 自带题签，请省略 layout")
        if d.get("position", "bottom") not in ("top", "bottom"):
            raise ValueError("题签 position 应为 top 或 bottom")
    if d["mode"] == "shared":
        required(d.get("shared"), "scene")
        if "style" in d["shared"]:
            required(d["shared"], "style")
    seen = set()
    for card in d["cards"]:
        required(card, "id", "title", "scene")
        if not re.fullmatch(r"[0-9]{2,4}", card["id"]) or card["id"] in seen:
            raise ValueError("id 须为不重复的 2–4 位数字字符串")
        seen.add(card["id"])
        if "style" in card:
            required(card, "style")
        if d["mode"] in ("evolution", "custom"):
            required(card.get("back"), "title", "scene")
            if "style" in card["back"]:
                required(card["back"], "style")
        if d["mode"] == "flip":
            required(card, "answer", "hint")
            for key in ("title", "answer", "hint"):
                if len(card[key].splitlines()) != 1 or card[key] != card[key].strip():
                    raise ValueError(f"{key} 须为无首尾空白的单行文字")
        if d["mode"] == "attributes":
            required(card, "stats")
    return d


def sheets(d, side):
    if side == "back":
        if d["mode"] in ("front", "attributes", "flip"):
            return
        if d["mode"] == "shared":
            yield "back-shared", [dict(d["shared"], id="shared", title="")]
            return
    step = d.get("batch", 4)
    for i in range(0, len(d["cards"]), step):
        cards = d["cards"][i : i + step]
        if side == "back":
            cards = [
                dict(
                    c,
                    **{
                        k: c["back"][k]
                        for k in ("title", "scene", "style")
                        if k in c["back"]
                    },
                )
                for c in cards
            ]
        yield f"{side}-{i // step + 1:02d}", cards


def brief(d, side, cards):
    count = len(cards)
    grid = (
        "一枚，居中，占画面宽度 94%"
        if count == 1
        else (
            f"严格 2×2 等分，按左上、右上、左下、右下画前 {count} 枚，每枚占全图宽度 46%，其余格完全透明"
        )
    )
    lines = [
        f"创作方形高清透明 PNG 圆卡原稿《{d['series']}》。{grid}。",
        (
            "俯视平面图。每枚完整正圆、独立居中、圆内实底，圆外完全透明。无投影、无串格、无水印，"
            "完整外圈不碰边，耳朵道具不出圈。不出现说明文字、外部标题及额外角色。角色占直径约 70%。"
        ),
    ]
    if "theme" in d:
        lines.append("创作主题：" + d["theme"])
    shared = cards[0]["id"] == "shared"
    if shared:
        lines.append("全套通用背面。旋转对称徽章，不透露单卡身份，无编号无字。")
    else:
        lines.append("如有参考图，锁定角色外观。全套共性：" + d["identity"])
        if side == "back":
            lines.append(
                "必须以对应的已审核正面作参考，保留身份、编号、位置与造型线索。"
            )
            if d["mode"] == "evolution":
                lines.append(
                    "进化背面：道具升级、变换姿态、扩大场景，保留职业线索，不能只换色。"
                )
        if d["mode"] == "flip":
            position = "顶部" if d.get("position") == "top" else "底部"
            lines.append(
                f"严禁画文字、数字、题签或答案。{position} 22% 仅铺背景，关键线索避开这块区域。"
            )
        elif d.get("layout") == "label":
            lines.append(
                "不得画任何文字和数字，顶部 14% 和底部 24% 给后期徽章、标题留空间。"
            )
        else:
            lines.append(
                "圆内顶部小号编号徽章，底部清晰大号简体中文弧形名牌，文字逐字准确，只出现指定编号和标题。"
            )
    for pos, c in enumerate(cards):
        style = c.get("style", d.get("style", "pencil"))
        location = "居中" if count == 1 else ["左上", "右上", "左下", "右下"][pos]
        label = (
            ""
            if shared or d["mode"] == "flip" or d.get("layout") == "label"
            else f"编号 {c['id']}，标题「{c['title']}」。"
        )
        lines.append(f"{location}：{label}{STYLES.get(style, style)}。{c['scene']}")
    return "\n".join(lines) + "\n"


def plan(source, folder):
    d = read_design(source)
    prompts = {}
    for side in ("front", "back"):
        for name, cards in sheets(d, side):
            prompts[name] = brief(d, side, cards)
    folder.mkdir(parents=True, exist_ok=False)
    (folder / "raw").mkdir()
    (folder / "prompts").mkdir()
    (folder / "design.json").write_text(
        json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    for name, content in prompts.items():
        (folder / "prompts" / f"{name}.txt").write_text(content, encoding="utf-8")
    print(
        f"{len(d['cards'])} 张，预计 {len(prompts)} 张原稿（不含重试）。目标有效直径 ≥ "
        f"{math.ceil(d.get('diameter_mm', 45) * 300 / 25.4)} px。"
    )
    print("按提示词生成到 raw/：" + ", ".join(n + ".png" for n in prompts))

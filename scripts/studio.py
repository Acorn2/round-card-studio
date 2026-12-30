"""Plan a host image job or export an immutable round-card edition."""

import argparse
import hashlib
import json
import math
import sys
import tempfile
from pathlib import Path

from artwork import (
    attribute_face,
    flip_face,
    label,
    load_png,
    locate,
    normalize,
    preview,
    question,
    retitle,
    thumbnail,
)
from design import plan, read_design, sheets


def build(project, fronts_only=False, font=None, titles=()):
    d = read_design(project / "design.json")
    mode = "front" if fronts_only else d["mode"]
    allowed = {f"front-{c['id']}" for c in d["cards"]}
    if mode in ("evolution", "custom"):
        allowed.update(f"back-{c['id']}" for c in d["cards"])
    local_text = d.get("layout") == "label" or d["mode"] == "flip"
    if set(titles) - allowed or (titles and local_text):
        raise ValueError("指定的重排标题目标不存在或不是完整卡面")
    if (local_text or mode == "attributes" or titles) and not font:
        raise ValueError("请用 --font 指定支持所需字符的字体文件")
    size_mm = d.get("diameter_mm", 45)
    limit = math.ceil(size_mm * 300 / 25.4)
    output = project / "renders"
    output.mkdir(exist_ok=True)
    seen = {}
    log = []
    warnings = []
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        stage = Path(tmp)
        fronts = []
        backs = []
        icons = {}
        for side in ["front"] if mode == "front" else ["front", "back"]:
            target = stage / (side + "s")
            target.mkdir()
            for name, cards in sheets(d, side):
                sheet = None
                for i, card in enumerate(cards):
                    key = card["id"]
                    single = project / "overrides" / f"{side}-{key}.png"
                    if single.exists():
                        path, image, grid, pos = single, load_png(single), 1, 0
                    else:
                        path = project / "raw" / f"{name}.png"
                        if sheet is None:
                            sheet = load_png(path)
                        image, grid, pos = sheet, (1 if len(cards) == 1 else 2), i
                    try:
                        box, dims = locate(image.getchannel("A"), pos, grid)
                    except ValueError as exc:
                        raise ValueError(f"{path.name} {side} {key}：{exc}") from exc
                    art = image.crop(box)
                    face = normalize(art, card.get("style", d.get("style")) == "pixel")
                    px = min(art.width, *dims)
                    if px < limit:
                        warnings.append(f"{side} {key} 有效直径 {px}px 小于 {limit}px")
                    if max(dims) / min(dims) > 1.04:
                        warnings.append(f"{side} {key} 轮廓偏差较大 {dims}，检查边框")
                    digest = hashlib.sha256(face.tobytes()).hexdigest()
                    if digest in seen:
                        raise ValueError(f"{side} {key} 与 {seen[digest]} 图片重复")
                    seen[digest] = f"{side} {key}"
                    if d["mode"] == "flip":
                        if mode == "flip":
                            icons[key] = thumbnail(face)
                        question(face, d, card, font)
                    elif d.get("layout") == "label" and key != "shared":
                        label(face, card, font)
                    if f"{side}-{key}" in titles:
                        retitle(face, card, font)
                    file = target / f"{key}.png"
                    face.save(file, dpi=(face.width * 25.4 / size_mm,) * 2)
                    (fronts if side == "front" else backs).append(file)
                    log.append(
                        {
                            "id": key,
                            "side": side,
                            "title": card["title"],
                            "file": str(file.relative_to(stage)),
                            "source": str(path.relative_to(project)),
                            "cell": pos + 1,
                            "crop": box,
                            "diameter_px": px,
                            "original_axes": dims,
                        }
                    )
        if mode in ("attributes", "flip"):
            for card in d["cards"]:
                file = stage / "backs" / f"{card['id']}.png"
                if mode == "flip":
                    face = flip_face(icons.pop(card["id"]), d, card, font)
                else:
                    face = attribute_face(card, font)
                face.save(file, dpi=(face.width * 25.4 / size_mm,) * 2)
                backs.append(file)
                log.append(
                    {
                        "id": card["id"],
                        "side": "back",
                        "title": card["answer"] if mode == "flip" else card["title"],
                        "file": str(file.relative_to(stage)),
                        "source": "answer" if mode == "flip" else "stats",
                    }
                )
        columns = min(4, math.ceil(math.sqrt(len(fronts))))
        preview(fronts, columns, stage / "preview-front.png")
        if backs:
            preview(backs, min(columns, len(backs)), stage / "preview-back.png")
            paired = backs * len(fronts) if mode == "shared" else backs
            preview(
                [p for pair in zip(fronts, paired, strict=True) for p in pair],
                4 if mode == "flip" and len(fronts) >= 4 else 2,
                stage / "preview-pairs.png",
                tile=330,
            )
        manifest = {
            "design": d,
            "retitled": list(titles),
            "font": Path(font).name if font else None,
            "rendered_mode": mode,
            "images": log,
            "warnings": warnings,
        }
        (stage / "cards.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        number = (
            max((int(p.name) for p in output.iterdir() if p.name.isdigit()), default=0)
            + 1
        )
        dest = output / f"{number:03d}"
        stage.rename(dest)
    for warning in warnings:
        print("注意：", warning, file=sys.stderr)
    print(
        f"{dest} · {len(fronts)} 正面，{len(backs)} 背面。请看图核对文字、身份和配对。"
    )
    return dest


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="cmd", required=True)
    p = commands.add_parser("plan", help="新建设计快照及每批生图提示")
    p.add_argument("design", type=Path)
    p.add_argument("project", type=Path)
    b = commands.add_parser("build", help="从原稿生成一个新版本")
    b.add_argument("project", type=Path)
    b.add_argument("--fronts-only", action="store_true")
    b.add_argument("--font", type=Path)
    b.add_argument(
        "--retitle",
        action="append",
        default=[],
        metavar="SIDE-ID",
        help="只重排底部短标题，如 back-04",
    )
    a = cli.parse_args()
    try:
        if a.cmd == "plan":
            plan(a.design, a.project)
        else:
            build(a.project, a.fronts_only, a.font, a.retitle)
    except (OSError, ValueError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()

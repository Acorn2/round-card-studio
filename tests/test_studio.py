import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/studio.py"
sys.path.insert(0, str(ROOT / "scripts"))
from artwork import locate
from design import read_design, sheets


def sheet(path, colors):
    grid = 1 if len(colors) == 1 else 2
    im = Image.new("RGBA", (320 * grid, 320 * grid))
    draw = ImageDraw.Draw(im)
    for idx, color in enumerate(colors):
        x, y = 160 + 320 * (idx % grid), 145 + 320 * (idx // grid)
        # Deliberately off-centre rows.
        draw.ellipse((x - 140, y - 140, x + 139, y + 139), fill=color)
    im.save(path)


class Studio(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "cards"
        self.design = self.root / "input.json"
        self.data = read_design(ROOT / "examples/erqi/adventure.json")

    def run_cli(self, *args, ok=True):
        result = subprocess.run(
            [sys.executable, str(CLI), *args],
            check=False,
            text=True,
            capture_output=True,
            cwd=self.root,
        )
        self.assertEqual(result.returncode, 0 if ok else 2, result.stderr)
        return result

    def plan(self, ok=True):
        self.design.write_text(json.dumps(self.data))
        return self.run_cli("plan", self.design, self.project, ok=ok)

    def test_plan_order_and_defaults(self):
        self.plan()
        prompt = (self.project / "prompts/back-01.txt").read_text(encoding="utf-8")
        for pos, c in zip(["左上", "右上", "左下", "右下"], self.data["cards"]):
            line = next(l for l in prompt.splitlines() if l.startswith(pos))
            self.assertIn(c["back"]["title"], line)
            self.assertIn(c["id"], line)
        self.plan(ok=False)
        cards = self.data["cards"]
        self.data["cards"] = cards * 2 + cards[:1]
        self.assertEqual(
            [len(group) for _, group in sheets(self.data, "front")], [4, 4, 1]
        )

    def test_ids_and_missing_back(self):
        for invalid in ("01", "../name", True):
            self.data["cards"][1]["id"] = invalid
            self.plan(ok=False)
        self.data["cards"][1]["id"] = "02"
        del self.data["cards"][1]["back"]
        self.plan(ok=False)
        self.assertFalse(self.project.exists())

    def test_pairs_and_override(self):
        self.plan()
        raw = self.project / "raw"
        sheet(raw / "front-01.png", ["red", "green", "blue", "yellow"])
        self.run_cli("build", self.project, "--fronts-only")
        self.run_cli("build", self.project, ok=False)
        sheet(raw / "back-01.png", ["cyan", "white", "orange", "purple"])
        run = self.run_cli("build", self.project)
        self.assertIn("有效直径", run.stderr)
        out = self.project / "renders/002"
        log = json.loads((out / "cards.json").read_text(encoding="utf8"))
        self.assertEqual(len(log["images"]), 8)
        self.assertTrue((out / "preview-pairs.png").exists())
        with (
            Image.open(out / "fronts/03.png") as front,
            Image.open(out / "backs/03.png") as back,
        ):
            self.assertEqual(front.size, (1024, 1024))
            self.assertEqual(front.getpixel((512, 512)), (0, 0, 255, 255))
            self.assertEqual(back.getpixel((512, 512)), (255, 165, 0, 255))
            self.assertEqual(front.getpixel((0, 0))[3], 0)
            self.assertEqual(
                front.getchannel("A").tobytes(), back.getchannel("A").tobytes()
            )
        old = (out / "backs/03.png").read_bytes()
        (self.project / "overrides").mkdir()
        sheet(self.project / "overrides/back-03.png", ["pink"])
        self.run_cli("build", self.project)
        latest = self.project / "renders/003"
        self.assertEqual(old, (out / "backs/03.png").read_bytes())
        self.assertNotEqual(old, (latest / "backs/03.png").read_bytes())
        self.assertEqual(
            (out / "backs/04.png").read_bytes(), (latest / "backs/04.png").read_bytes()
        )

    def test_repeated_image_rejected(self):
        self.data["cards"] = self.data["cards"][:1]
        self.plan()
        for side in ("front", "back"):
            sheet(self.project / f"raw/{side}-01.png", ["red"])
        self.assertIn("重复", self.run_cli("build", self.project, ok=False).stderr)
        self.assertEqual(list((self.project / "renders").iterdir()), [])

    def test_tracked_examples(self):
        root = ROOT / "examples/erqi"
        for source in root.glob("*.json"):
            read_design(source)
        published = root / "adventure"
        data = json.loads((published / "cards.json").read_text(encoding="utf-8"))
        self.assertEqual(data["design"], read_design(root / "adventure.json"))
        seen = set()
        alpha = None
        for img in data["images"]:
            with Image.open(published / img["file"]) as face:
                self.assertEqual(face.size, (1024, 1024))
                self.assertEqual(face.mode, "RGBA")
                current = face.getchannel("A").tobytes()
                if alpha is None:
                    alpha = current
                self.assertEqual(current, alpha)
                self.assertGreaterEqual(img["diameter_px"], 532)
                seen.add((img["id"], img["side"]))
        self.assertEqual(
            seen,
            {
                (c["id"], side)
                for c in data["design"]["cards"]
                for side in ("front", "back")
            },
        )

    def test_custom_style_override_and_single_batch(self):
        self.data.update(mode="custom", batch=1)
        self.data["cards"][1]["back"]["style"] = "水墨竹林"
        self.plan()
        text = (self.project / "prompts/back-02.txt").read_text(encoding="utf-8")
        self.assertIn("水墨竹林", text)
        self.assertNotIn("进化背面", text)
        self.assertNotIn("疾风信使", text)

    def test_shared(self):
        self.data.update(mode="shared", shared={"scene": "爪印徽章"})
        self.data["cards"] = self.data["cards"][:2]
        self.plan()
        sheet(self.project / "raw/front-01.png", ["blue", "red"])
        sheet(self.project / "raw/back-shared.png", ["navy"])
        self.run_cli("build", self.project)
        out = self.project / "renders/001"
        self.assertEqual([p.name for p in (out / "backs").iterdir()], ["shared.png"])
        self.assertTrue((out / "preview-pairs.png").exists())

    def test_bad_image_and_shifted_grid(self):
        for box in (None, (0, 0, 249, 249), (24, 64, 241, 190)):
            im = Image.new("L", (250, 250))
            if box:
                ImageDraw.Draw(im).ellipse(box, fill=255)
            with self.assertRaises(ValueError):
                locate(im, 0, 1)
        im = Image.new("L", (600, 600))
        draw = ImageDraw.Draw(im)
        draw.ellipse((10, 2, 289, 281), fill=255)
        draw.ellipse((10, 290, 289, 569), fill=255)
        first, _ = locate(im, 0, 2)
        second, _ = locate(im, 2, 2)
        self.assertLess(second[1], 300)
        self.assertLess(first[3], second[1])

    def test_family_examples_and_math(self):
        folder = ROOT / "examples/family"
        gallery = (folder / "README.md").read_text(encoding="utf-8")
        for name in (
            "math",
            "sea",
            "idioms",
            "home",
            "words",
            "nature",
            "poetry",
            "detective",
            "feelings",
            "story",
            "promise",
        ):
            self.assertIn(f"]({name}.png)", gallery)
            self.assertIn(f"]({name}.json)", gallery)
            design = read_design(folder / f"{name}.json")
            self.assertEqual(design["mode"], "flip")
            self.assertEqual(len(design["cards"]), 4)
            with Image.open(folder / f"{name}.png") as im:
                self.assertGreater(im.width, im.height)
                im.verify()
        for card in read_design(folder / "math.json")["cards"]:
            a, b = map(int, card["title"].removesuffix(" = ?").split(" + "))
            first, part, rest = map(int, card["hint"].split(" + "))
            self.assertEqual((first, part + rest, first + part), (a, b, 10))
            self.assertEqual(int(card["answer"]), a + b)

    def test_input_comparisons(self):
        for name in ("photo-to-cards.png", "doodle-to-cards.png"):
            for page in ("README.md", "README.en.md", "examples/family/README.md"):
                self.assertIn(name, (ROOT / page).read_text(encoding="utf-8"))
            with Image.open(ROOT / "examples/family" / name) as im:
                self.assertGreater(im.width, im.height)
                im.verify()
            with Image.open(ROOT / "examples/family" / name) as im:
                self.assertFalse(im.getexif())

    def test_flip_prompt_has_no_printed_fields(self):
        self.data = read_design(ROOT / "examples/family/sea.json")
        self.plan()
        prompts = self.project / "prompts"
        self.assertEqual([p.name for p in prompts.iterdir()], ["front-01.txt"])
        prompt = (prompts / "front-01.txt").read_text(encoding="utf-8")
        self.assertIn(self.data["theme"], prompt)
        self.assertNotIn(self.data["play"], prompt)
        for card in self.data["cards"]:
            self.assertNotIn(card["answer"], prompt)
            self.assertNotIn(card["title"], prompt)
        for args in ([], ["--fronts-only"]):
            self.assertIn(
                "--font", self.run_cli("build", self.project, *args, ok=False).stderr
            )
        self.run_cli("build", self.project, "--retitle", "front-01", ok=False)

    def test_invalid_flip(self):
        for key, val in (
            ("theme", ""),
            ("play", None),
            ("position", "left"),
            ("layout", "label"),
            ("answer", ""),
            ("hint", "two\nlines"),
        ):
            self.data = read_design(ROOT / "examples/family/math.json")
            obj = self.data["cards"][0] if key in ("answer", "hint") else self.data
            obj[key] = val
            self.plan(ok=False)
        self.assertFalse(self.project.exists())

    def test_flip_roundtrip(self):
        # Use any available TrueType font with ASCII text for portable CI.
        from PIL import ImageFont

        try:
            font = ImageFont.truetype(
                os.environ.get("CARD_FONT", "DejaVuSans.ttf"), 48
            ).path
        except OSError:
            self.skipTest("Set CARD_FONT to exercise local typesetting")
        self.data.update(
            mode="flip",
            series="Quiz",
            theme="Math",
            play="Try it",
            cards=[
                {"id": k, "scene": k, "title": "1 + 2", "answer": "3", "hint": "2 + 1"}
                for k in ("20", "03")
            ],
        )
        self.plan()
        sheet(self.project / "raw/front-01.png", ["red", "blue"])
        self.run_cli("build", self.project, "--fronts-only", "--font", font)
        self.assertFalse((self.project / "renders/001/backs").exists())
        self.run_cli("build", self.project, "--font", font)
        out = self.project / "renders/002"
        data = json.loads((out / "cards.json").read_text(encoding="utf-8"))
        self.assertEqual(
            [i["file"] for i in data["images"]],
            ["fronts/20.png", "fronts/03.png", "backs/20.png", "backs/03.png"],
        )
        for key in ("20", "03"):
            with (
                Image.open(out / f"fronts/{key}.png") as front,
                Image.open(out / f"backs/{key}.png") as back,
            ):
                self.assertEqual(front.getpixel((512, 512)), back.getpixel((512, 260)))
                self.assertEqual(
                    front.getchannel("A").tobytes(), back.getchannel("A").tobytes()
                )
        self.data["cards"][0]["hint"] = "long" * 50
        (self.project / "design.json").write_text(json.dumps(self.data))
        self.assertIn(
            "文字过长",
            self.run_cli("build", self.project, "--font", font, ok=False).stderr,
        )
        self.assertFalse((self.project / "renders/003").exists())

    def test_attribute_and_label_require_font(self):
        self.data.update(mode="attributes", layout="label")
        self.data["cards"] = self.data["cards"][:1]
        self.data["cards"][0]["stats"] = "风力 90"
        self.plan()
        self.assertIn("--font", self.run_cli("build", self.project, ok=False).stderr)
        self.assertFalse((self.project / "prompts/back-01.txt").exists())


if __name__ == "__main__":
    unittest.main()

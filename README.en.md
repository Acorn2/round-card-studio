# Round Card Studio

[中文](README.md) · [Agent instructions](SKILL.md) · [Example series](examples/erqi/adventure.json)

Design illustrated pogs from a theme, drawing or pet photo. The host agent plans the artwork, generates transparent PNGs and reviews the result. A local Pillow pipeline extracts individual discs, normalizes both faces, pairs stable IDs and exports previews. See [four styles](examples/erqi/styles.png) and [four transformations](examples/erqi/adventure/preview-pairs.png).

## Eleven ways to play

Each pair shows a front on the left and its reverse on the right. The Chinese examples combine [ocean vocabulary](examples/family/sea.png), [addition](examples/family/math.png), [illustrated idioms](examples/family/idioms.png) and [shared chores](examples/family/home.png).

![Four pairs of picture discs with locally typeset answers or parent actions](examples/family/overview.png)

Explore [Chinese characters](examples/family/words.png), [leaf shapes](examples/family/nature.png), [poetry](examples/family/poetry.png), [deduction](examples/family/detective.png), [feelings](examples/family/feelings.png), [storytelling](examples/family/story.png) and [family agreements](examples/family/promise.png).

### From a photo to four feelings

![Erqi's red-vest photo and four colored pencil scenes](examples/family/photo-to-cards.png)

The photo and an existing character illustration guided the four portraits. Flip the [cards](examples/family/feelings.png) for a possible feeling and a conversation starter.

### From a doodle to a story

![AI-simulated doodle and four plush-toy adventures](examples/family/doodle-to-cards.png)

The drawing on the left is an AI-generated example of a child's doodle. It was used as the reference for all four scenes. Notice the uneven eyes, single tooth and red boots.

Pick a [theme and activity](references/themes.md), then choose a style independently. The [example gallery](examples/family/README.md) links to editable JSON. For example, keep a child's dinosaur drawing as the character and swap an evolution back for a math puzzle.

## Try it

Open this repository in an image-capable agent and ask it to follow [SKILL.md](SKILL.md). No Skill installation is required. If already installed, attach a reference and ask

> Use $round-card-studio to make four character discs. Show a different medium for each profession and an evolved version on the reverse.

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

[License](LICENSE) · [Artwork and references](THIRD_PARTY_NOTICES.md)

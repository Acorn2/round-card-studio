# Round Card Studio

[中文](README.md) · [Agent instructions](SKILL.md) · [Example series](examples/erqi/adventure.json)

Design illustrated pogs from a theme, drawing or pet photo. The host agent plans the artwork, generates transparent PNGs and reviews the result. A local Pillow pipeline extracts individual discs, normalizes both faces, pairs stable IDs and exports previews. See [four styles](examples/erqi/styles.png) and [four transformations](examples/erqi/adventure/preview-pairs.png).

Place the repository in a skill directory as `round-card-studio`. In a new session, attach a reference and ask:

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

Each source is a single disc or a row-major 2×2 sheet with clear transparent gutters and solid interiors. Use `overrides/back-03.png` for a single replacement. Inspect each new edition under `renders`. Scripts report source resolution and geometry issues. Check spelling, pairing and identity visually. No network calls or API keys are needed for local processing.

[License](LICENSE) · [Artwork and references](THIRD_PARTY_NOTICES.md)

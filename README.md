<p align="center">
  <img src="assets/banner.svg" alt="Logo Trace Film — Draw a logo along the edges of moving footage" width="100%">
</p>

<p align="center">
  <a href="README.zh-CN.md"><strong>简体中文</strong></a>　·　<a href="#install">📦 Install</a>　·　<a href="#first-film">🎬 First film</a>　·　<a href="#your-footage">🎯 Your footage</a>　·　<a href="references/recipe.md">📐 Recipe</a>　·　<a href="#credits">🤝 Credits</a>
</p>

A line starts on the engraved rim of an antique clock. Halfway around, the shot cuts to a railway station. The same line finishes the circle on a marble clock face.

<p align="center">
  <img src="assets/clocks.gif" width="480" alt="One white line follows the rims of two real clocks, then traces the hands">
  <br>
  <sub>5.5 seconds · Photographs by Brooke Campbell and Wilfredo Rodríguez · <a href="examples/SOURCES.md">Sources</a></sub>
</p>

**Logo Trace Film** is an agent skill with a standalone Python renderer. Start with real footage. Find an edge that belongs in your logo, line up the shot, then draw along it. The subject can move while the mark holds still. Both photographs above are included. The renderer works offline and needs no image generator or API key.

## Install

Download **logo-trace-film.zip** from Releases and extract it. Alternatively use **Code → Download ZIP** and rename the extracted folder to `logo-trace-film`.

**For Codex**, copy the folder to `~/.codex/skills/logo-trace-film/` or the equivalent under your custom `CODEX_HOME`. Check that `SKILL.md` sits directly inside it. Start a new session. For another agent that reads `SKILL.md`, use its own skills directory.

**For the renderer**, open a terminal in the folder containing `SKILL.md`. You can use it without an agent. Use Python 3.11–3.13. The examples were tested on Windows with Python 3.13.

<details open>
<summary><strong>🪟 Windows · PowerShell</strong></summary>

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/trace.py render examples/clocks.json out/clocks.mp4
```

</details>

<details>
<summary><strong>🐧 Linux · 🍎 macOS</strong></summary>

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/trace.py render examples/clocks.json out/clocks.mp4
```

</details>

Open **`out/clocks.mp4`**. You should see the silent film above. Open [clocks.json](examples/clocks.json) to see the edit. The cut comes at 1.5 seconds, while the first stroke is still moving. The second stroke follows the hands. At 4.25 seconds the photograph begins to fade, leaving just the lines.

## First film

The second example is a calibration exercise. [The script](scripts/demo.py) draws an oscilloscope and a dial so you can test the fit against known coordinates. Watch the wave pass over the left side and under the right.

<p align="center"><img src="assets/preview.gif" width="448" alt="Generated test plates showing opposite depth order at two crossings"></p>

Use your environment's Python below. In PowerShell replace `python` with `.\.venv\Scripts\python.exe` if the environment is inactive.

```sh
python scripts/trace.py demo out/demo
```

Open `out/demo/film.mp4`. The command saves the test plates, the colour mark and an editable recipe alongside it. Use an empty directory for a second run. In `dial.png` the rim has a radius of 144 pixels. Its centre is (600, 360). Moving the shot 120 pixels left and 90 up puts it exactly on the target.

![Four source points and their positions on the output canvas](assets/landmarks.svg)

In [examples/ring.json](examples/ring.json) the points run clockwise from the top. `from` uses source pixels and `to` uses the finished frame.

```json
{
  "from": [[600,216], [744,360], [600,504], [456,360]],
  "to":   [[480,126], [624,270], [480,414], [336,270]]
}
```

Now draw just the circle.

```sh
python scripts/trace.py check examples/ring.json
python scripts/trace.py render examples/ring.json out/ring.mp4
```

Make a copy of the recipe beside the original. Change `2.6` to `1.4` and render the copy. The pen now takes half the time to complete the circle. The cut still falls at three seconds.

## Your footage

### 🎞️ Give the agent a shot to solve

Put your SVG, video clips and a transparent, full-frame PNG of the final mark in a project folder. Open the project in your agent and try this prompt.

> Use $logo-trace-film with mark.svg, dial.mp4, wire.mov and final.png. Trace the cable bend first. Match the outer ring to the dial, keeping its centre still across the cut. Show me a frame just before and after the ring crosses the cable. Then render a 1080p draft and keep the editable recipe.

The renderer reads SVG **path data** in JSON. Convert shapes to paths and flatten transforms before copying `d`. With a raster-only logo, draw the paths first.

### 📷 Find footage by shape

Try “watch dial straight on” or “cable bend overhead”. Look at the beginning, middle and end of a clip. A perfect edge in one frame can turn into an ellipse as the camera moves. If your agent can search the web, try this second prompt.

> Find a front-on shot of a pressure gauge. I need two seconds of clear rim with space around it for cropping. Prefer real video, then still photography. Give me a source link, usage terms and the best time range for each candidate.

Record the source and terms in a [shot list](examples/SOURCES.md). The CLI reads local files.

### 🧭 Choose how the shot moves

| What you see | What to use |
| --- | --- |
| A locked camera or photo | `from` and `to` with three or more matching points |
| An object with textured corners | First-frame landmarks and `"track": true` |
| Drift, blur or an object passing in front | Corrected positions in `keys` or a shorter cut |
| A line passing both behind and in front | Split the loop into two arcs and put the subject between them in the layer list |

The fit allows translation, rotation and uniform scale. A steeply tilted dial can look elliptical. Choose another angle if its rim no longer fits a circle. The [recipe guide](references/recipe.md) covers moving shots, crossing masks, colour artwork and sound.

### 🔎 Check, then export

```sh
python scripts/trace.py check out/demo/film.json --width 3840
python scripts/trace.py render out/demo/film.json out/film-4k.mp4 --width 3840
```

On a 16∶9 canvas this yields 3840 × 2160. Paths render at output size. Detail in the footage depends on the source. `max_error` measures landmark disagreement. `min_margin` measures spare pixels at the frame edges. A perfect score on two anchors can still hide a mismatch halfway along the curve. Pause there and look.

<details>
<summary><strong>🛠️ Common fixes and tests</strong></summary>

- **Uncovered frame edge** — use a wider shot or shorten the pan.
- **Track lost** — pick corners on the same rigid surface or key the shot manually.
- **A gap opens at a join** — restrict `crossings` to the intended overlaps. See the right arc in `out/demo/film.json`.
- **No audio** — add `"music": "mix.wav"` alongside `shots`. The renderer accepts one premixed track and ignores camera audio.
- **Verify the setup** — run `python -m unittest discover -s scripts -v`. The suite includes a full encode and decode.

</details>

## Credits

The visual starting point was [*Nature or Nothing*](https://mobile.adquan.com/case2/detail-318035), the Mercedes-EQ campaign by [Leo Burnett Colombia](https://adsofbrands.net/en/ads/mercedes-benz-eq-nature-or-nothing-1/14501). The shot that stuck with us was the close-up of a muzzle. Look at the lines around the nose before the graphic appears.

Thanks to the people who published these projects. Each helped us work out a different part of the edit.

| Project | What we learned |
| --- | --- |
| [CityArc · 万城一弧](https://github.com/yijun12138-afk/CityArc-Film-Skill/tree/c15673680ddbf5db22c388f32dfeb13228357fcb/cityarc-film) | Carrying one curve across unrelated scenes |
| [claude-promo](https://github.com/wish-motion/skills/tree/cb36ccb0b01bd2382f74c4fe08df06634f1c7ba3/claude-promo) | Calibrating the centre and radius of an arc |
| [match-cut-finder](https://github.com/qiyascc/ai-skills/tree/828c3760da3185e5d21b177af1df1dc9bf7b8a03/skills/match-cut-finder) | Comparing shape and position across shots |
| [svg-animation](https://github.com/iart-ai/web-animation-skills/tree/4aeef54b92e68befcc13c78474921daffb879e81/skills/svg-animation) | Timing a continuous stroke |
| [Claude Motion Design](https://github.com/howseen-ai/claude-motion-design/tree/3d90d349ef3fdde9b7e89de4df4a2159c9e8697f) | Reviewing a sequence at exact timestamps |

The Python renderer runs independently of those skills. It uses [OpenCV](https://opencv.org/), [NumPy](https://numpy.org/), [svg.path](https://pypi.org/project/svg.path/), [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) and [FFmpeg](https://ffmpeg.org/).

[MIT license](LICENSE) for the code and documentation. The [two photographs](examples/SOURCES.md) are CC0. No campaign footage or music is bundled.

<p align="center">
  <img src="assets/banner.svg" alt="Logo Trace Film — Draw a logo along the edges of moving footage" width="100%">
</p>

<p align="center">
  <a href="README.md"><strong>English</strong></a>　·　<a href="#安装">📦 安装</a>　·　<a href="#对齐练习">🎬 对齐练习</a>　·　<a href="#换成自己的素材">🎯 换成自己的素材</a>　·　<a href="references/recipe.md">📐 参数表</a>　·　<a href="#致谢">🤝 致谢</a>
</p>

留意第 1.5 秒。白线沿着老钟的金属刻纹走了半圈，镜头已经换到了车站。剩下的半圈，刚好落在大理石钟面的镶边上。

<p align="center">
  <img src="assets/clocks.gif" width="480" alt="两张真实钟面照片接成一个圆，白线接着画出指针">
  <br>
  <sub>5.5 秒 · 摄影 Brooke Campbell、Wilfredo Rodríguez · <a href="examples/SOURCES.md">照片出处</a></sub>
</p>

**Logo Trace Film** 是一套实景描线的 Agent Skill，也可以当作独立的 Python 工具使用。先在已有的照片和视频里找出 Logo 的一段轮廓，再移动整个镜头，让白线沿着那条边走。画面在动，标志的位置始终固定。

上面用到的两张照片已经放进仓库。装好依赖，断网也能渲染，不需要生图服务或 API 密钥。

## 安装

从 Releases 下载 **logo-trace-film.zip** 并解压。也可以点 **Code → Download ZIP**，解压后把目录改名为 `logo-trace-film`。

**在 Codex 里使用**，把整个目录放到 `~/.codex/skills/` 下。如果设置了 `CODEX_HOME`，就用它下面的 `skills/`。确认文件位置是 `skills/logo-trace-film/SKILL.md`，然后开一个新会话。其他支持 `SKILL.md` 的工具可用各自的技能目录。

**只想先看效果**，直接在有 `SKILL.md` 的目录打开终端。建议用 Python 3.11–3.13。这里用 Windows 和 Python 3.13 做过测试。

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

打开 **`out/clocks.mp4`**，就能看到上面的无声短片。打开 [clocks.json](examples/clocks.json)，试着改动三个时间点。

| 时间 | 画面 | 对应设置 |
| --- | --- | --- |
| 1.50 秒 | 白线画到正下方，切换钟面 | 第一镜的 `until` |
| 2.92 秒 | 从分针尖端开始往回画 | 第二笔的 `time` 起点 |
| 4.25 秒 | 刻度和纹理慢慢隐去，只留下线 | 第二镜的 `fade_out` 起点 |

## 对齐练习

下面这组示波器和表盘是[用代码画的测试图](scripts/demo.py)，方便逐个像素检查。看波形左右两端，左边压在圆环上，右边从圆环下面穿过去。

<p align="center"><img src="assets/preview.gif" width="448" alt="波形与表盘交错的程序测试片"></p>

后续命令里的 `python` 指虚拟环境中的解释器。PowerShell 没激活环境时，用 `.\.venv\Scripts\python.exe` 替换它。

```sh
python scripts/trace.py demo out/demo
```

打开 `out/demo/film.mp4`。同一目录里有素材和 `film.json`。再次运行时换一个空目录，避免覆盖旧工程。

要复现下面这条圆，只需要打开生成的 `dial.png`。它的圆心在 (600, 360)，半径 144 像素。往左挪 120 像素，往上挪 90 像素，圆心就落到了画面正中。

![原图和输出画面上，从上方开始顺时针选择的四个对应点](assets/landmarks.svg)

[ring.json](examples/ring.json) 里的 `from` 是原图坐标，`to` 是成片坐标。两组点从正上方开始，按相同的顺序排列。

```json
{
  "from": [[600,216], [744,360], [600,504], [456,360]],
  "to":   [[480,126], [624,270], [480,414], [336,270]]
}
```

```sh
python scripts/trace.py check examples/ring.json
python scripts/trace.py render examples/ring.json out/ring.mp4
```

在原目录复制一份配置，把副本里的 `2.6` 改成 `1.4`，再用副本渲染。画完这圈只用原来一半的时间，整个镜头仍然是 3 秒。

## 换成自己的素材

### 🎞️ 把任务交给 Codex

把矢量标志、视频和一张按最终位置排好的透明底 PNG 放进项目目录。下面的文件名换成自己的就能用。

> 用 $logo-trace-film 做一支标志短片。按 mark.svg 的轮廓，先沿 wire.mov 里的电缆弯道走线，再用 dial.mp4 的表盘接出外圈。切镜时圆心别动。给我看外圈经过电缆前后各一帧。最后落到 final.png，导出 1080p 预览，保留可编辑配置。

渲染器读取 JSON 中的 SVG 路径 `d`。如果自己写配置，先在矢量编辑器中把圆形、文字等转成路径，应用组内变换。只有位图时，先勾出需要绘制的线。

### 📷 还没找到合适的素材

从物体、角度和动作入手搜。例如「钟表 正面 特写」或「电缆 弯曲 俯拍」。优先看视频的开头、中段和结尾。第一帧是正圆，镜头绕过去以后可能就成了椭圆。把作者、原始链接和使用条件记在[素材表](examples/SOURCES.md)里。

> 帮我找一段仪表盘正面实拍，圆周至少有两秒清晰可见，四周要留出裁切空间。只选能核对发布许可的素材，列出出处和适合走线的时间段。找不到合适的视频就看实拍照片。

联网找素材由具备搜索能力的助手完成。命令行渲染器只读本地文件。

### 🧭 选对齐方式

| 拍到的画面 | 处理方法 |
| --- | --- |
| 照片或固定机位 | 用 `from` 和 `to` 标出至少三个对应点 |
| 运动物体上有清楚的纹理 | 标好首帧，设置 `"track": true` |
| 遮挡、模糊或跟踪漂移 | 用 `keys` 校正关键帧，或者裁掉不稳的部分 |
| 同一条环一侧在前、一侧在后 | 拆成两段弧，把被穿过的物体放在两段弧之间 |

程序能平移、旋转、等比缩放。透视变化太大时，换个拍摄角度更合适。关键帧、前后遮挡、音轨和原色标志的写法见[参数表](references/recipe.md)。

### 🔎 检查和导出

```sh
python scripts/trace.py check out/demo/film.json --width 3840
python scripts/trace.py render out/demo/film.json out/film-4k.mp4 --width 3840
```

16∶9 画布会输出 3840 × 2160。白线按输出尺寸绘制，摄影细节取决于原素材。`max_error` 是对应点的最大偏差，`min_margin` 是画面四角还剩的素材余量。只选两个点时，误差为零也可能出现中段不贴边，记得暂停看一眼。

<details>
<summary><strong>🛠️ 常见问题和测试</strong></summary>

- **Uncovered frame edge**　画面露边了。找取景更宽的素材，或剪短平移过大的部分。
- **Track lost**　换到同一物体上纹理明显的位置，或者改用手动关键帧。
- **接缝处有缺口**　用 `crossings` 限定擦除范围，参考 `out/demo/film.json` 里的右半圆。
- **没有声音**　在 `shots` 同级添加 `"music": "mix.wav"`。工具接收一条混好的音轨，忽略原视频声音。
- **跑测试**　执行 `python -m unittest discover -s scripts -v`，其中包含完整编码和解码。

</details>

## 致谢

最初的灵感来自 [Leo Burnett Colombia](https://adsofbrands.net/en/ads/mercedes-benz-eq-nature-or-nothing-1/14501) 为 Mercedes-EQ 制作的 [《Nature or Nothing》](https://mobile.adquan.com/case2/detail-318035)。片中有个动物鼻子和嘴的特写。白线还没画完，就能从那几道天然的轮廓里认出标志了。

制作过程中参考了这些开源项目。谢谢愿意把方法和代码分享出来的作者。

| 项目 | 借鉴的做法 |
| --- | --- |
| [CityArc · 万城一弧](https://github.com/yijun12138-afk/CityArc-Film-Skill/tree/c15673680ddbf5db22c388f32dfeb13228357fcb/cityarc-film) | 让不同地点的弧线在同一处接上 |
| [claude-promo](https://github.com/wish-motion/skills/tree/cb36ccb0b01bd2382f74c4fe08df06634f1c7ba3/claude-promo) | 校准圆心和半径 |
| [match-cut-finder](https://github.com/qiyascc/ai-skills/tree/828c3760da3185e5d21b177af1df1dc9bf7b8a03/skills/match-cut-finder) | 按形状和位置挑选能接在一起的镜头 |
| [svg-animation](https://github.com/iart-ai/web-animation-skills/tree/4aeef54b92e68befcc13c78474921daffb879e81/skills/svg-animation) | 控制笔画沿路径推进的时间 |
| [Claude Motion Design](https://github.com/howseen-ai/claude-motion-design/tree/3d90d349ef3fdde9b7e89de4df4a2159c9e8697f) | 在指定时间点反复检查画面 |

这套渲染器可以单独运行。底层使用 [OpenCV](https://opencv.org/)、[NumPy](https://numpy.org/)、[svg.path](https://pypi.org/project/svg.path/)、[imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) 和 [FFmpeg](https://ffmpeg.org/)。

代码和文档使用 [MIT 许可](LICENSE)。[两张摄影作品](examples/SOURCES.md) 保留 CC0 标记。仓库没有打包广告原片或配乐。

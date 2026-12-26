# 音乐mv (Music MV Agent Skill)

先核对音频与逐句时间轴。01 提炼整曲语义，04 从语义推导事件，09 回填镜号，12 核对歌词与成片。默认仅显示同步歌词，前奏和间奏不加字，不叠剧情对白、日期或片名。详见[歌词到镜头](references/story-and-scriptwriting.md)。

**新作先读歌词，再问画风。** 未指定画风时展示[八项画风菜单](references/styles-and-transitions.md)并等待选择，全自动也不跳过。已有明确选择、返修沿用或明确委托代选时直接记录。只在选用像素人物时启用原像素规范。

- 01 像素游戏 RPG 风 · 怀旧游戏感，像素小人、对话框与节拍判定
- 02 纸艺拼贴绘本 · 手剪白边、旧报纸、胶带与碎片拼合
- 03 中国水墨 · 宣纸留白、浓淡墨色与一点朱砂
- 04 蜡笔／水彩绘本 · 温暖纸纹、蜡笔排线和水彩晕染
- 05 皮影戏 · 暖灯幕布、透光雕纹与关节影偶
- 06 纸艺立体书 · 有厚度的纸偶、折页弹起与前后景深
- 07 孔版印刷 Risograph · 蓝粉黄套印、细颗粒与轻微错版
- 08 星露谷式田园像素风 · 仅环境 · 斜俯视小镇、四季植被、昼夜灯火

08 只设置故事环境。可回复“角色 01，环境 08”。单选 08 时保留已定人物画风，人物未定且需要绘制时只追问“人物想用哪种画风？可选 01–07 或自定义。”纯环境镜头无需追问。其他画风已明确时不额外强制选择环境。


主控调度 29 个可单独调用的制作模块。安装时保留整个仓库目录。可直接指定某个子目录里的 SKILL.md，也可以从[主控](SKILL.md)启动。兼容旧版脚本，默认本地转写。

有歌词的新作从歌词推导故事，不索要题材或个人经历。用户主动给出的事实与禁区优先。人物默认完整全身，必须复核双臂实际可见、脚底、主体朝向与位移。执行[调度与可见性规范](references/staging.md)，新审片必须提供 --staging staging.json。

## 制作架构

![29 个模块与验收](references/MV-Architecture.svg)

[方法与来源](references/methods.md) · [角色动作导演](references/performance.md) · [步态检查](references/gait.md)

五项候选方法已写入本地流程，无需安装第三方仓库。独立观众无法参与时必须标明自查。

## 制作顺序

| 独立 Skill | 产物 |
|---|---|
| [01 音乐分析与字幕](./skills/01-music/SKILL.md) | song.md、lyrics.srt、节拍与段落时间表 |
| [02 参考视频拆解](./skills/02-reference/SKILL.md) | style.md、分时段接触表或无视频时的风格假设 |
| [03 美术总监](./skills/03-art-direction/SKILL.md) | ART_DIRECTION.md、关键段落色稿与小尺寸灰度对照 |
| [04 歌词理解与叙事](./skills/04-story/SKILL.md) | lyrics-map.json、由歌词推导的 script.md |
| [05 情绪与潜台词](./skills/05-subtext/SKILL.md) | beats.md，列出场次、秒数、欲望、掩饰、破绽、选择和结果 |
| [05B 剧情动作指导](./skills/05b-action-direction/SKILL.md) | action-plan.json、动作因果表、静音走位草图 |
| [05C 表演节奏设计](./skills/05c-timing/SKILL.md) | 情绪落点、反应间隔与停顿表 |
| [06 角色外观设计](./skills/06-character-design/SKILL.md) | cast.md、三视图与黑色剪影对照、角色 ID 表 |
| [06B 真人动作参考分析](./skills/06b-motion-reference/SKILL.md) | 参考来源、时间码、关节和接触表 |
| [06C 高清角色像素化](./skills/06c-pixel-source/SKILL.md) | 色板、轮廓和像素精度规范 |
| [07 像素角色绘制](./skills/07-sprite/SKILL.md) | character.js、像素网格或分层路径、cast.png 与动作测试图 |
| [07B 像素角色精修](./skills/07b-pixel-finish/SKILL.md) | 精修前后对照、远中近三档角色、左右腿遮挡表 |
| [07C 多尺寸角色一致性](./skills/07c-multiscale/SKILL.md) | 远中近景对照与锚点表 |
| [08 场景环境设计](./skills/08-environment/SKILL.md) | sets.md、场景灰盒、分层背景及带角色比例的场景样图 |
| [08B 空间比例监督](./skills/08b-scale/SKILL.md) | 人物、门、家具、地平线标尺图 |
| [09 电影分镜导演](./skills/09-shot-direction/SKILL.md) | storyboard.md、cuts.json、全镜头草图 storyboard.png |
| [09B 摄影机运动指导](./skills/09b-camera/SKILL.md) | 镜位、轨迹、焦点及安全区 |
| [09C 角色动作指导导演](./skills/09c-performance-director/SKILL.md) | performance.json 与逐人试演表 |
| [09D 动作力学与弧线](./skills/09d-motion-principles/SKILL.md) | 关节弧线、惯性与接触帧 |
| [10 人物演绎与动作](./skills/10-acting/SKILL.md) | acting.json、每角色连续动作试片、关键姿势表 |
| [10B 步态与动作真实性](./skills/10b-gait/SKILL.md) | steps.json、步态报告、正常及慢放样片 |
| [10C 面部表情导演](./skills/10c-face/SKILL.md) | 目光、眉眼、嘴角与眨眼轨道 |
| [10D 人物互动导演](./skills/10d-interaction/SKILL.md) | 接触点、道具归属与双人反应表 |
| [10E 头发与服装动力学](./skills/10e-secondary/SKILL.md) | 风向、发梢、衣摆、挂件次级轨道 |
| [10F 独立动画画面质检](./skills/10f-animation-qc/SKILL.md) | 动作序列、异常帧及修复清单 |
| [11 代码动画与渲染](./skills/11-render/SKILL.md) | renderAt(t) 或等价帧函数、逐镜样帧、mv.mp4、qa_summary.json、repeats.json |
| [11B 全片视觉连续性监督](./skills/11b-continuity/SKILL.md) | 跨镜对照、人物状态和道具台账 |
| [11C 独立观众审片](./skills/11c-audience/SKILL.md) | 盲看记录、理解偏差和节奏问题 |
| [12 审美与交付验收](./skills/12-aesthetic-review/SKILL.md) | review.json、按镜头组织的证据、decision.json 和返工记录 |

## 审美验收

总分至少 85/100，七项各自达到满分的 75%。镜头缺证据、角色连续性未审核、存在画面复用或技术失败均不能通过。评分由实际审片者填写，脚本处理证据、门槛和返工清单。

[运行示例、评分依据与回退规则](references/aesthetic-review.md) · [十个项目的方法映射](references/methods.md) · [原有制作细则](references/production-details.md)

从仓库根目录运行 `python -m unittest discover -s tests` 测试门槛逻辑。安装审片工具另需 `python -m pip install opencv-python numpy pillow`。项目素材和审片证据建议存放在仓库外。

## 安装与使用

### 1. 安装 Skill

将本仓库克隆或复制到你使用的 Agent 对应的 `skills` 目录即可：

- **Antigravity / 通用 `.agents` 规范**：
  ```bash
  git clone https://github.com/ddddy626/music-mv-skill.git .agents/skills/音乐mv
  ```
- **Claude Code**：
  ```bash
  git clone https://github.com/ddddy626/music-mv-skill.git .claude/skills/音乐mv
  ```
- **Cursor / Codex / 其他支持 SKILL.md 的客户端**：
  将整个 `音乐mv` 文件夹放到对应工具的 `skills/` 目录中。

### 2. 环境依赖（建议提前安装）

- **FFmpeg**（必需，用于音视频合成、抽帧与响度检测）
- **Python 3.9+** 及常用音频分析库：
  ```bash
  pip install librosa numpy
  # 可选：用于自动语音转歌词字幕（若已用剪辑软件导出 lyrics.srt 可不装）
  pip install openai-whisper
  # 可选：用于 qa_check.py 静止段帧差计算
  pip install pillow
  ```
- **Node.js 18+**（用于 Canvas / p5.js / HyperFrames 等代码渲染流程）
- **HyperFrames**（可选，若环境中已安装可优先配合使用；未安装时 Skill 会自动使用 HTML/Canvas + 逐帧捕获 + FFmpeg 方案）

### 3. 启动制作

在你的 AI Agent 对话框中直接说：

> 「使用 **音乐mv** skill，帮我做一支音乐 MV」

Agent 先检查歌曲和字幕，只询问缺失的素材。

### 本地字幕与跨镜头去重

已有匹配 SRT 时直接复用。首次使用可在虚拟环境中执行以下命令，模型首次加载需要下载，音频留在本地。

```bash
python -m pip install faster-whisper imageio-ffmpeg opencv-python numpy
python scripts/local_srt.py song.mp3 --language zh --out lyrics.srt
```

用户明确要求全自动时，Agent 保留剧本与分镜检查，跳过中间审批。为重复歌词设计新事件和独立构图。渲染后运行 `python scripts/check_repeats.py mv.mp4 cuts.json`，用镜头起始秒数数组（如 `[0, 4.2, 10.7]`）检查非连续镜头。退出码 2 时查看 `repeats.json`，结合分镜总览人工复核。详见 [制作流程](SKILL.md)。

## 辅助脚本独立用法

### 音频分析脚本 `scripts/analyze_audio.py`

```bash
# 分析 BPM、节拍点、能量段落、最后一个重音点，输出 JSON 与 Markdown 摘要
python scripts/analyze_audio.py song.mp3 --out-md song_metrics.md --out-json song_metrics.json

# 同时尝试调用本机 Whisper 转写 lyrics.srt（目录已有 lyrics.srt 时自动跳过）
python scripts/analyze_audio.py song.mp3 --transcribe --whisper-model medium
```

### 成片质检脚本 `scripts/qa_check.py`

```bash
# 一键检测：响度 LUFS 对比 + 每 0.5 秒静止帧差检测 + 按歌词时间抽帧
python scripts/qa_check.py --video mv.mp4 --audio song.mp3 --srt lyrics.srt --out-dir qa_report
```

---

## 融合参考的 GitHub 开源 Skill

本 Skill 在角色精细骨骼绘制、高清防模糊渲染与强剧情可视化叙事方面吸收融合了以下开源社区实践：

- **角色骨骼与代码视频渲染**：[`heygen-com/hyperframes`](https://github.com/heygen-com/hyperframes)、[`OpenMontageInc/OpenMontage`](https://github.com/OpenMontageInc/OpenMontage)（`svg-character-animation`：`svgOrigin` 关节枢轴与多部位表演）、[`Sunwood-ai-labs/hyperframes-motion-reel-skill`](https://github.com/Sunwood-ai-labs/hyperframes-motion-reel-skill)、[`remotion-dev/skills`](https://github.com/remotion-dev/skills)
- **编剧结构与可视化导演分镜**：[`jtydhr88/screenwriting-skills`](https://github.com/jtydhr88/screenwriting-skills)、[`zenstory-ai/drama-skills`](https://github.com/zenstory-ai/drama-skills)、[`62656456/ai-film-skills`](https://github.com/62656456/ai-film-skills)

---

## License

[MIT](./LICENSE)

含人物的项目须核对 05B 剧情动作与 07B 精修记录。普通侧面走跑按 [10B 步态规范](references/gait.md) 导出实际轨迹，审片时传入 --steps，未验证不得交付。


像素 MV 默认使用[复古大头全身像素角色](references/pixel-cast.md)。03、06、06C、07–07C、10C、11、12 共用同一套比例、眼型、色板和渲染规则。用户明确指定其他画风时按指定风格执行。

细腻档采用原生高清合成与分景别绘制，禁止放大低分辨率角色充当高清。新作品先列禁用旧角色与道具。09C 按[角色动作导演规范](references/performance.md)逐人排演，10F 复核，11B–11C 与 12 对照成片。缺少真人参考或独立观众时不得声称完成相应实测。

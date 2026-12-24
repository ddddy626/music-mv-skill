# 音乐mv (Music MV Agent Skill)

一个**不限定 AI 模型**的交互式代码驱动音乐 MV 制作 Skill。

它不是传统“抽卡式” AI 视频生成器，而是引导你的 AI Coding Agent 通过**写代码逐帧绘制画面 + 踩音乐节拍 + 对齐歌词字幕 + 合成视频**的方式，一步一步向你提问、索取素材并确认阶段成果，直至做出一支完整、风格统一、角色不漂移的音乐 MV。

---

## 核心特色

- **不限定模型**：兼容任意支持 Agent Skills 的编程助手与大模型（Antigravity、Claude Code、Codex、Cursor、Gemini CLI 等），启动后不询问模型，先检查已有音频和字幕（默认本地转写）。
- **严格 6 步交互式引导**：默认逐步确认，也支持明确授权后全自动完成各阶段和质量检查。
- **先立剧再分镜的强剧情叙事**：融合 `screenwriting-skills`、`drama-skills` 与 `ai-film-skills` 规范，新增 **4A 短剧剧本 (`script.md`) → 4B 因果分镜 (`storyboard.md`)**，强制「因此/但是」因果链、贯穿道具弧线、反应镜头与**静音测试（Mute Test）**，告别散装歌词插画。
- **精细分层骨骼与高清防模糊引擎**：融合 `svg-character-animation`（`OpenMontageInc`）、`hyperframes` 与 `remotion` 规范，角色采用分层关节枢轴（`svgOrigin`）与次级摆动；严禁低分画布小数缩放、保证主角占屏比与原生 1080p / 高精整数倍像素锐度。
- **开箱即用的辅助脚本**：内置音频 BPM / 节拍 / 段落结构分析脚本与成片 LUFS 响度 / 静止帧 / 歌词对齐 / **拉普拉斯锐度防模糊** 4 合 1 自动质检脚本。
- **完整排错与学风格能力**：内置 3 种高效果代码画风、3 种丝滑转场方案、参考视频风格迁移流程，以及 **7 大常见成片毛病**修复清单。

---

## 完整制作流程

```text
启动 Skill（检查歌曲与字幕）
   │
   ▼
第 1 步：理解音乐 ──► 复用/本地 Whisper 获取 lyrics.srt + 检索解读 + BPM/节拍 ──► song.md（确认）
   │
   ▼
第 2 步：定画风   ──► 3 种高清画风各出 1920×1080 样图（或解析 reference.mp4）            ──► 选定画风
   │
   ▼
第 3 步：画角色   ──► 分层骨骼/高精像素封装 character.js + 三视图与表情表                ──► 确认造型与清晰度
   │
   ▼
第 4A 步：立剧本  ──► 一句话故事核 + 贯穿道具弧线 + 因果链                               ──► script.md（确认）
   │
   ▼
第 4B 步：拆分镜  ──► 逐镜因果与动作变化 + 反应镜头 + 转场方案 + 静音测试                ──► storyboard.md（确认）
   │
   ▼
第 5 步：草图整片 ──► 先出关键帧总览 storyboard.png ──► 高清无模糊渲染 mv.mp4            ──► 响度/字幕/静止/锐度自动质检
   │
   ▼
第 6 步：精修发布 ──► 对照 7 大毛病清单精准返修 ──► 截高清封面帧 & 发布前检查
```

---

## 目录结构

```text
音乐mv/
├── SKILL.md                                     # 核心 Skill 主控指令（分步交互状态机）
├── README.md                                    # 项目说明文档
├── LICENSE                                      # MIT 开源协议
├── .gitignore
├── references/
│   ├── prompts-and-specs.md                     # 6 步流程 + 学参考视频风格的完整结构化提示词
│   ├── story-and-scriptwriting.md               # 强剧情编剧法则：script.md、因果链、贯穿道具与静音测试
│   ├── character-rig-and-hd-rendering.md        # SVG 分层骨骼 svgOrigin、高精像素与防模糊渲染铁律
│   ├── styles-and-transitions.md                # 3 种高清代码画风实现规范 & 3 种转场策略详解
│   └── qa-and-polish.md                         # 7 大常见毛病诊断修复手册 & 发布前检查清单
└── scripts/
    ├── analyze_audio.py                         # BPM / 节拍点 / 段落能量 / 最后重音检测 + 可选 Whisper 转写
    └── qa_check.py                              # FFmpeg 响度(LUFS) / 静止帧差 / 歌词抽帧 / 拉普拉斯锐度质检
```

---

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

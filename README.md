# 音乐mv (Music MV Agent Skill)

一个**不限定 AI 模型**的交互式代码驱动音乐 MV 制作 Skill。

它不是传统“抽卡式” AI 视频生成器，而是引导你的 AI Coding Agent 通过**写代码逐帧绘制画面 + 踩音乐节拍 + 对齐歌词字幕 + 合成视频**的方式，一步一步向你提问、索取素材并确认阶段成果，直至做出一支完整、风格统一、角色不漂移的音乐 MV。

---

## 核心特色

- **不限定模型**：兼容任意支持 Agent Skills 的编程助手与大模型（Antigravity、Claude Code、Codex、Cursor、Gemini CLI 等），启动后不询问模型，先检查已有音频和字幕。
- **严格 6 步交互式引导**：每一步先沟通确认再执行，绝不闷头跑完浪费时间与 Token。
- **防角色漂移架构**：强制将主角封装为独立代码模块（`character.js`），所有镜头复用同一角色资产。
- **开箱即用的辅助脚本**：内置音频 BPM / 节拍 / 段落结构分析脚本与成片 LUFS 响度 / 静止帧 / 歌词对齐自动质检脚本。
- **完整排错与学风格能力**：内置 3 种最适合代码绘制的爆款画风、3 种丝滑转场方案、参考视频风格迁移流程，以及 5 大常见成片毛病修复清单。

---

## 完整制作流程

```text
启动 Skill（检查歌曲与字幕）
   │
   ▼
第 1 步：理解音乐 ──► 转写 lyrics.srt + 检索解读 + librosa 测 BPM/节拍 ──► 输出 song.md（用户核对）
   │
   ▼
第 2 步：定画风   ──► 3 种画风各出 1920×1080 样图（或解析 reference.mp4）──► 用户选定画风
   │
   ▼
第 3 步：画角色   ──► 封装独立模块 character.js + 输出三视图与表情表      ──► 用户确认造型
   │
   ▼
第 4 步：剧本分镜 ──► 逐句歌词分镜 + 抽象歌词拆解 + 相邻镜头转场方案      ──► 输出 storyboard.md（用户确认）
   │
   ▼
第 5 步：草图整片 ──► 先出关键帧总览 storyboard.png ──► 确认后渲染 mv.mp4 ──► FFmpeg 响度/字幕自动质检
   │
   ▼
第 6 步：精修发布 ──► 对照 5 大毛病清单精准返修 ──► 截高清封面帧 & 发布前检查
```

---

## 目录结构

```text
音乐mv/
├── SKILL.md                          # 核心 Skill 主控指令（分步交互状态机）
├── README.md                         # 项目说明文档
├── LICENSE                           # MIT 开源协议
├── .gitignore
├── references/
│   ├── prompts-and-specs.md          # 6 步流程 + 学参考视频风格的完整结构化提示词
│   ├── styles-and-transitions.md     # 3 种代码画风实现规范 & 3 种转场策略详解
│   └── qa-and-polish.md              # 5 大常见毛病诊断修复手册 & 发布前检查清单
└── scripts/
    ├── analyze_audio.py              # BPM / 节拍点 / 段落能量 / 最后重音检测 + 可选 Whisper 转写
    └── qa_check.py                   # FFmpeg 响度(LUFS)核验 / 每 0.5s 帧差静止检测 / 歌词抽帧核对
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

### Codex 自动生成字幕

连接 **AccurateScribe.ai – Transcribe** 后，Codex 在需要新字幕时自动打开字幕生成窗口。请在窗口内选择或拖入歌曲，插件无法直接读取聊天附件。生成完成后，可让 Codex 取回并保存为 `lyrics.srt`。窗口打不开时可使用 [AccurateScribe 网页](https://accuratescribe.ai/transcribe)。

已有匹配字幕时默认复用。希望音频留在本机时，请指定“仅本地转写”。此时使用本地 Whisper。节拍分析和渲染仍需本地音频。

---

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

## License

[MIT](./LICENSE)

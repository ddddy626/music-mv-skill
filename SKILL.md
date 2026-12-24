---
name: 音乐mv
description: 制作代码驱动的音乐 MV、像素动画和叙事短片，负责从音频分析、剧本、美术和表演到高清渲染、逐镜审美验收。支持分阶段确认或授权后全自动执行。
---

# 音乐 MV 主控

先核对用户已给的音频、参考片、字幕、画幅、版本和审核偏好。复用匹配素材，不询问 AI 模型。不上传用户音频到外部服务，除非用户明确选择该服务。缺少音频时只询问必要输入。没有参考片也能制作。

## 调度

下表是执行顺序。每到一站读取对应的 SKILL.md，按输入、产物和验收条件操作。路径相对仓库根目录，项目产物放在独立版本目录。只要求单项任务时直接选择对应模块，不强制生成整片。模块由当前 Agent 顺序调用，不要求并行代理或外部插件。

| 阶段 | 移交产物 |
|---|---|
| [01 音乐分析与字幕](./skills/01-music/SKILL.md) | song.md、lyrics.srt、节拍与段落时间表 |
| [02 参考视频拆解](./skills/02-reference/SKILL.md) | style.md、分时段接触表或无视频时的风格假设 |
| [03 美术总监](./skills/03-art-direction/SKILL.md) | ART_DIRECTION.md、关键段落色稿与小尺寸灰度对照 |
| [04 故事编写](./skills/04-story/SKILL.md) | script.md、按场次编号的事件表 |
| [05 情绪与潜台词](./skills/05-subtext/SKILL.md) | beats.md，列出场次、秒数、欲望、掩饰、破绽、选择和结果 |
| [05B 剧情动作指导](./skills/05b-action-direction/SKILL.md) | action-plan.json、动作因果表、静音走位草图 |
| [06 角色外观设计](./skills/06-character-design/SKILL.md) | cast.md、三视图与黑色剪影对照、角色 ID 表 |
| [07 像素角色绘制](./skills/07-sprite/SKILL.md) | character.js、像素网格或分层路径、cast.png 与动作测试图 |
| [07B 像素角色精修](./skills/07b-pixel-finish/SKILL.md) | 精修前后对照、远中近三档角色、左右腿遮挡表 |
| [08 场景环境设计](./skills/08-environment/SKILL.md) | sets.md、场景灰盒、分层背景及带角色比例的场景样图 |
| [09 电影分镜导演](./skills/09-shot-direction/SKILL.md) | storyboard.md、cuts.json、全镜头草图 storyboard.png |
| [10 人物演绎与动作](./skills/10-acting/SKILL.md) | acting.json、每角色连续动作试片、关键姿势表 |
| [10B 步态与动作真实性](./skills/10b-gait/SKILL.md) | steps.json、步态报告、正常及慢放样片 |
| [11 代码动画与渲染](./skills/11-render/SKILL.md) | renderAt(t) 或等价帧函数、逐镜样帧、mv.mp4、qa_summary.json、repeats.json |
| [12 审美与交付验收](./skills/12-aesthetic-review/SKILL.md) | review.json、按镜头组织的证据、decision.json 和返工记录 |

每站完成时在项目工作目录记录 stage、输入版本、产物路径、检查证据与状态。状态只使用待做、待评、通过、返工。恢复中断任务时从最早未通过或输入已变更的模块继续。不得修改 skill 安装目录内的文件来记录项目进度。

默认在音乐、风格、剧本、角色、分镜和样片完成后分别确认。用户授权自动制作、跳过审核或只要成品时，把所有阶段暂停改为内部检查，保留逐镜验收。已有选择不再问。默认横屏 1920×1080、30 fps、保留原音、底部字幕。若缺少执行所需的素材或权限，完成独立环节后明确说明阻碍。

## 制作与返工约束

- 01–03 按[原有制作细则](references/production-details.md)核对音乐和参考，[画风手册](references/styles-and-transitions.md)确定画法，先定明暗层次再加细节。
- 04–05 按[剧本规范](references/story-and-scriptwriting.md)确定事件和潜台词。剧本影响色稿时同步 03。06–08 执行[角色骨骼与高清规范](references/character-rig-and-hd-rendering.md)。默认代码绘制，混合素材需遵从用户偏好。
- 09–10 核对静音复述、每镜首中尾、角色朝向、道具归属和重复副歌的新事件。禁止用旧画面换色、裁切、镜像或倒放填时长。11 按[制作细则](references/production-details.md)中 5A、5B 编码并执行原有质检。[旧提示词](references/prompts-and-specs.md)仅供对应阶段参考。
- 12 是独立交付门槛。执行[审美验收](references/aesthetic-review.md)，技术合格不自动产生审美分数。低分按报告退回对应模块，修改上游时重做受影响的下游产物。保留旧版本，重新抽帧和验收。不得把待评或失败版本称为成品。
- 通过后交付视频与字幕，说明实际验证范围及残余限制。发布检查按[排错手册](references/qa-and-polish.md)和制作细则执行，不代替用户发布。

[方法来源与适配说明](references/methods.md)

含人物的项目须核对 05B 剧情动作与 07B 精修记录。普通侧面走跑按 [10B 步态规范](references/gait.md) 导出实际轨迹，审片时传入 --steps，未验证不得交付。

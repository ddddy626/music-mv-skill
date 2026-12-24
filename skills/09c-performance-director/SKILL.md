---
name: mv-performance-director
description: 用于音乐 MV 与角色动画的角色动作指导导演，可按镜头单独调用。交付performance.json 与逐人试演表。
---

# 09C 角色动作指导导演

读取主控与相关的剧本、角色、分镜和时间轴。单项任务只处理请求范围。缺少证据时明确记录限制。

题材由创作者提供。新作缺题材时先问，不能从歌曲自行决定，即使全自动也一样。明确授权代选或返修已有作品时记录依据。人物默认完整全身，必须复核双臂实际可见、脚底、主体朝向与位移。执行[调度与可见性规范](../../references/staging.md)，新审片必须提供 --staging staging.json。

## 执行

把 05B 的剧情目标落实到每一位演员。逐镜写 shot、actor、trigger、intent、start、beats、end、result，每个 beat 标 frame、verb、support、target。主角有明确的预备、执行和回收，对手用延迟反应改变下一拍。先排眼神、头、肩、胯、手、重心，再编指尖和呼吸。读取 ../../references/performance.md。

## 交付与返工

交付performance.json 与逐人试演表。按镜头和角色统计，只有位移、同一动作套多个情绪、两人同步摆手都退回。短暂静止须写明原因与下一次反应。运行 scripts/check_performance.py 核对动作表与出场表。 记录输入版本、镜号和复查证据。涉及第三方工具时遵守主控的本地处理与授权范围。

全流程通过后进入 [09D 动作力学与弧线](../09d-motion-principles/SKILL.md)。

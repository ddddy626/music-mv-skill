# 平地侧面走跑验收

在渲染器里使用 scripts/gait.cjs 或按相同字段输出。它是独立编写的二维示例，适用于《晴天》约 80 单位高的造型，腿段各 13，鞋底偏移 5。不要照搬到其他比例。水平位移按实际根节点累计前进量计算，向左先在角色坐标求解再整体镜像。不要把时间、相机平移或背景滚动直接当步幅。

```js
const gait = require('./scripts/gait.cjs')
const tracks = {}
function sample(id, frame, distance, run) {
  const pose = gait(distance, run)
  ;(tracks[id] ??= []).push({frame, travel:distance, run, ...pose})
  return pose // 用同一组 hip、L/R.knee、ankle 绘制，不另算脚位
}
for(let i=0;i<90;i++) sample('15-girl', i, i*3, true)
require('fs').writeFileSync('steps.json',JSON.stringify(tracks))
```

轨迹按镜号、角色和连续片段分组。每帧 frame 为递增整数，run 为布尔值，travel 为累计距离。hip、knee、ankle 为相对根节点横坐标和相对地面的纵坐标，向下为正。sole 为校正镜头后的地面坐标，支撑时 down 为真。示例以踝正下方为接触点。脚掌滚动、斜坡和异形角色要换用对应接触模型。短片段另附同速完整周期。禁止以示例数据替代成片轨迹。

```sh
python scripts/check_gait.py steps.json
python scripts/review_gate.py prepare --staging staging.json --video mv.mp4 --audio song.mp3 --cuts cuts.json --cast cast.json --steps steps.json --out review
python scripts/review_gate.py check --video mv.mp4 --out review
```

prepare 后照常填 review.json。全片无可检测步态时可省略 --steps，并在审片记录说明原因。旧审片包兼容。普通走跑漏传时由 12 对照 action-plan.json 和镜号清单退回。阈值为本项目绘制容差，骨长变化 1%，支撑漂移 0.5 原生绘制单位。检查器不从视频反推关节，不推断片段是否齐全。还要检查镜头起停、衣物遮挡、足尖朝向、地面速度、对侧摆臂和最后像素取整。

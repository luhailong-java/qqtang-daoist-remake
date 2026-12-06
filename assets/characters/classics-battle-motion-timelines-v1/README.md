# 春节人物动作时间轴

这里汇总 81 条离线预览时间轴，共 271 个帧位。各方向和动作覆盖见下表。时间使用各批原预览文件内的毫秒值，正式节拍和画面仍待用户目验。

| 动作 | 角色和方向 | 帧序与预览时间 |
| --- | --- | --- |
| 跑步 | 关羽、林冲、孙悟空、赵云，各东、北、西、南 | 着地 A、腾空 A、着地 B、腾空 B。120／80／120／80 毫秒，循环 |
| 跑步 | 诸葛亮，东、北、西、南 | 同一帧序。90／70／90／70 毫秒，循环 |
| 受击恢复 | 四位常用角色，各东、北、西、南 | 受击、恢复、站姿。140／120／260 毫秒 |
| 受击回正 | 诸葛亮，东、北、西、南 | 站姿、受击、回正、站姿。90／90／120／160 毫秒 |
| 淘汰 | 四位常用角色，各东、北、西、南 | 站姿、失力过渡、离场末姿。各角色沿用对应来源的预览时间 |
| 放泡 | 四位常用角色和诸葛亮，各东、北、西、南 | 站姿、伸掌、站姿。100／160／160 毫秒 |
| 入泡 | 诸葛亮，南 | 站姿、泡壁升起、闭合。340 毫秒，一次 |
| 困中 | 诸葛亮，南 | 闭合、左挣动、回中、右挣动。690 毫秒，循环 |
| 出泡 | 诸葛亮，南 | 闭合、开裂、张开、落地、回正、站姿。755 毫秒，一次 |
| 胜利收势 | 诸葛亮，南 | 蓄势、行礼、收势。150／190／240 毫秒，一次 |
| 落败收势 | 诸葛亮，南 | 垂手、俯身、收势。160／220／265 毫秒，一次 |

[跑步素材](../../../docs/SPRING_FESTIVAL_FOUR_DIRECTION_RUN_20261204.md) · [诸葛亮跑步](../../../docs/SPRING_FESTIVAL_ZHUGE_LIANG_AIR_STRIDE_20261205.md) · [受击恢复](../../../docs/SPRING_FESTIVAL_RECOVERY_AND_ENCOUNTERS_20261204.md) · [诸葛亮受击回正](../classics-zhuge-liang-hurt-motion-v1/README.md) · [淘汰过渡](../../../docs/SPRING_FESTIVAL_ELIMINATION_AND_SOUND_20261205.md) · [常用角色放泡](../classics-bubble-place-v1/README.md) · [诸葛亮放泡](../classics-zhuge-liang-bubble-place-v1/README.md) · [诸葛亮困泡过程](../classics-zhuge-liang-bubble-motion-v1/README.md) · [诸葛亮胜负收势](../classics-zhuge-liang-result-motion-v1/README.md)

[时间轴清单](manifest.json) 的 `clips` 字段提供角色、动作、朝向、单次或循环、总时长，以及每帧的项目相对路径、SHA-256、开始时间和持续时间。每帧为 256 × 256 RGBA，地轴用左上原点表示为 `(128,224)`，导入 Unity 时使用左下原点归一化坐标 `(0.5,0.125)`，以文件原尺寸为画布。Unity 可用 `startMs / 1000` 作为关键帧时间，以 `durationMs / 1000` 保留末帧时长。正式节拍、每单位像素值和装备挂点由对应项目验收补证。

在项目根目录使用 Python 和 Pillow 可检查清单，并按任一轨道导出带透明背景的回放。例如：

```powershell
python -B assets/characters/classics-battle-motion-timelines-v1/prepare.py --check
python -B assets/characters/classics-battle-motion-timelines-v1/prepare.py --replay zhuge-liang-run-e .artifacts/zhuge-liang-run-e.apng
python -B assets/characters/classics-battle-motion-timelines-v1/prepare.py --replay guan-yu-bubble-place-s .artifacts/guan-yu-bubble-place-s.apng
python -B assets/characters/classics-battle-motion-timelines-v1/prepare.py --replay zhuge-liang-bubble-hold-s .artifacts/zhuge-liang-bubble-hold-s.apng
```

复验实际帧及预览的哈希、256 像素画布、可见透明边距、帧数和播放时长。与导出帧同画幅的 APNG 另外对照 Alpha 和合成像素，带底色的 GIF 和排版预览以原清单、时长和哈希绑定。回放以原透明 PNG 顺序重放。

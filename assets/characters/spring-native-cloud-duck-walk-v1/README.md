# 青羽云鸭四向行走

角色 41 的 `object/body/body14101_walk.img` 沿用右、背、左、前的四向索引。每向四帧，保留 100 × 100 声明画布和各帧的原生窗口、锚点及空位规则。金色蹼足交替支撑，软道冠和绢带随步幅有小幅跟随。

| 画面 | 项目路径与用途 |
| --- | --- |
| 身份原画 | [master.png](../motion-generated/transformations/avatar-41-qingyu-cloud-duck/master.png)，实际传入本轮生图，固定青白羽、宽嘴和玉绢 |
| 四向站姿 | [idle-four-directions-v1.png](../motion-generated/transformations/avatar-41-qingyu-cloud-duck/idle-four-directions-v1.png)，实际传入本轮生图，固定须与站姿一致的穿戴及朝向 |
| 四向步态原画 | [walk-master.png](walk-master.png)，本轮一次绘制的四向 16 格母版。[提示词](walk-prompt.txt) · [生成回执](walk-master.png.generation.json) |
| 向右 | [00](frames/00.png) · [01](frames/01.png) · [02](frames/02.png) · [03](frames/03.png) |
| 向背 | [04](frames/04.png) · [05](frames/05.png) · [06](frames/06.png) · [07](frames/07.png) |
| 向左 | [08](frames/08.png) · [09](frames/09.png) · [10](frames/10.png) · [11](frames/11.png) |
| 向前 | [12](frames/12.png) · [13](frames/13.png) · [14](frames/14.png) · [15](frames/15.png) |
| 原生尺寸目验 | [native-contact.png](native-contact.png)，对照原始位置与新成品可见像素 |

[逐帧坐标、透明度与 SHA-256](art-evidence.json) · [原生图形](body14101_walk.img) · [隔离覆盖清单](cloud-duck-walk-fixture-v1/manifest.json)

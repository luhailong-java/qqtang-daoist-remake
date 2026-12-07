# 林冲四向踢泡

足球玩法的 `bubble-kicked` 事件使用一张踢泡接触姿势。源图先按方向切分，再以支撑靴鞋底落点对齐。各 PNG 为透明 256 × 256，支撑位置为左上原点 `(128,224)`。对齐时保持角色四向同一缩放。

| 方向 | 游戏精灵 | 用途 |
| --- | --- | --- |
| 东 | [kick-e.png](kick-e.png) | 朝画面右侧，抬靴向右一拨。 [单次动作回放](e-kick-preview.apng) |
| 北 | [kick-n.png](kick-n.png) | 背朝镜头，抬靴向前并保留支撑靴。 [单次动作回放](n-kick-preview.apng) |
| 西 | [kick-w.png](kick-w.png) | 朝画面左侧，抬靴向左一拨。 [单次动作回放](w-kick-preview.apng) |
| 南 | [kick-s.png](kick-s.png) | 正对镜头，缩短透视的踢靴伸到身前。 [单次动作回放](s-kick-preview.apng) |

游戏碰撞成功时显示踢泡姿势 130 毫秒。回放用 90 / 130 / 160 毫秒比较站姿、踢泡、恢复站姿。泡体由对局独立绘制。人物图只包含角色及其随身武器。

- [master-v1.png](master-v1.png) 保存四向原画。[生成记录](master-v1.png.generation.json) 列出实际传入的参考、提示及工具回执。内置工具未披露实际型号和质量。
- [kick-poses-atlas.png](kick-poses-atlas.png) 合并四张精灵。[kick-contact-preview.png](kick-contact-preview.png) 展示 110 像素缩略、64 像素格及 40 像素格的缩放和泡体分层。
- [manifest.json](manifest.json) 列出程序读取的方向、时序、每帧路径、哈希、图集坐标和预览。[registration.json](registration.json) 记录支撑靴、踢靴和武器持握点。所有衍生图都从上述原画和该角色已发行站姿生成。

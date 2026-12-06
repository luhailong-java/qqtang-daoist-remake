# 春节道具拾取提示

按对局 `pickup` 事件的 `item` 值选择对应画稿，在拾取者的可见轮廓上方显示小图。现有角色示例上方留出 64 像素格 4 像素、32 像素格 2 像素的间隔。

| 现有道具值 | 提示图 | 图集位置 |
| --- | --- | --- |
| `needle` | [铜针与青玉针眼](needle.png) | 第 1 格 |
| `capacity` | [钴蓝玉印与米白十字](capacity.png) | 第 2 格 |
| `range` | [青花药瓶与金色云尾](range.png) | 第 3 格 |
| `speed` | [红靴、玉羽与风纹](speed.png) | 第 4 格 |

四张均为 128 × 128 RGBA，锚点 `(64,64)`，图集 512 × 128。叠层图按 64 和 32 像素格分别使用 38 和 19 像素宽提示，采用春灯道场地面与现有林冲朝南立姿。单次观察动图在现有角色上方播放一次提起与淡出。动图节拍仅供离线审看，拾取时机、效果和数值由现有对局逻辑负责。

[角色叠层与尺寸](scale-preview.png) · [单次动图](pickup-cues-preview.apng) · [图集](pickup-cues-atlas.png) · [事件映射和帧位](manifest.json) · [逐图实际参考](REFERENCE_IMAGES.md)

使用带 Pillow 的 Python 复验透明、图集回切、动图及小尺寸剪影。画面和正式接入待验。

```sh
python -B assets/effects/spring-item-pickup-cues-v1/prepare.py --check
```

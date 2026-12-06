# 春节探险波次提示

探险刷出一波怪物时，玉绢横牌从收幅、展幅过渡到落定。提示可由现有 `wave` 事件触发，`wave` 和 `monsters` 分别提供波次及数量。三波分别配一灯、双灯与铜灯兽徽章，信息文字在接入时按事件数据显示。

| 背板 | 离线预览时长 |
| --- | ---: |
| `01-folded.png` 收幅 | 75 ms |
| `02-unfurl.png` 展幅 | 100 ms |
| `03-settled.png` 落定 | 620 ms |

三张背板均为 768 × 176 RGBA，图集为 768 × 528。徽章位置固定在左上 `(91, 57)`、尺寸 88 × 88；运行文字区为 `[199,82,588,121)`。三帧的文字区均通过不透明度和暗面亮度检查。减少动态效果时可直接使用落定背板和对应徽章。

三段动图采用当前探险波次样例，795 毫秒为离线审看节拍。正式界面接入、节拍与用户目验待完成。 [第一波](wave-1-preview.apng) · [第二波](wave-2-preview.apng) · [首领波](wave-3-preview.apng) · [手机宽度预览](scale-preview.png) · [图集](wave-banner-atlas.png) · [逐图参考](REFERENCE_IMAGES.md) · [清单](manifest.json)

```sh
python -B assets/ui/spring-wave-banner-motion-v1/prepare.py --check
```

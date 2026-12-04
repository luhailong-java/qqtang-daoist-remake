# 团子灯灵受击

团子灯灵被爆泡命中且仍有生命时，可播放一次受击反应。四帧依序轻压、弹回、重新站稳、恢复表情。脚底锚点沿用步行与站姿，灯壳、冠珠和脚趾完整保留。外层命中特效可以单独叠放。

| 导出 | 内容 |
| --- | --- |
| `hit-01.png` | 缩身闭眼，85 ms |
| `hit-02.png` | 抬身弹回，95 ms |
| `hit-03.png` | 重心回中，110 ms |
| `hit-04.png` | 恢复站姿表情，130 ms |
| [受击图集](hit-atlas.png) | 768 × 768 RGBA，按行切成四个 384 × 384 方格 |
| [静态对照](hit-contact.png) · [单次播放](hit-preview.apng) | 122 / 64 像素对照和 420 ms 的受击预览 |

原点从左上起，四帧锚点为 `(192,361)`，361 是脚底像素框的下边界。从左下起的归一化锚点为 `(0.5, 23/384)`。顺序和时长用于资产预览，实战的生命与效果时序由游戏决定。

在仓库根目录用已安装 Pillow 的 Python 运行 `python -B assets/creatures/spring-festival-normal-hit-v1/prepare.py --check`，可核对母图与引用哈希、复拼每格，并逐帧核对 APNG 的图像和时长。定位与 PNG 编码使用同批步行目录的 `prepare.py`。画面待目验。

[离线交付数据](manifest.json) · [逐图参考](REFERENCE_IMAGES.md)

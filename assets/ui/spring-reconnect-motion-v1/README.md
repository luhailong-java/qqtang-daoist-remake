# 春节连接恢复提示

标题栏显示「连接恢复中」时，琥珀云珠在原回旋箭头外沿按上、右下、左下三拍循环。检测到实际连接恢复后，立即显示在线玉勾，并播放一次浅玉云绢收势。动效表达等待，节拍独立于网络请求次数和耗时。

| 用途 | 帧 | 离线节拍 |
| --- | --- | --- |
| 恢复中循环 | `retry-n.png`、`retry-se.png`、`retry-sw.png` | 每相 210 ms，整圈 630 ms |
| 已恢复反馈 | `online-ack.png`、`online-still.png` | 145 ms、135 ms，单次播放 |
| 静态显示 | `reconnecting-still.png`、`online-still.png` | 减少动态效果时直接使用 |
| 失效静态备选 | `connection-lost-still.png` | 供有独立失效状态的客户端使用 |

现有页面按在线布尔值切换两种标题栏文案。事件流出错后进入连接恢复提示，事件流开启或收到快照后恢复在线；手动恢复失败回登录。动效接入时可使用现存的恢复中及在线状态。标题栏的 6 像素圆点如换成圆牌，建议用 16–24 像素牌面；现有布局在宽度不超过 900 像素时隐藏这处标题栏提示。

帧画布为 164 × 164 RGBA，锚点 `(82, 82)`。图集为 656 × 328。三张静态圆牌以 128 像素原像素居中。两套动图、中心像素、图集重切、16 和 24 像素深浅底已做离线检查。界面接入、正式节拍与用户目验待完成。 [恢复中循环](retry-preview.apng) · [已恢复单次](recovered-preview.apng) · [缩放对照](scale-preview.png) · [清单](manifest.json) · [图集](reconnect-atlas.png) · [逐图参考](REFERENCE_IMAGES.md)

```sh
python -B assets/ui/spring-reconnect-motion-v1/prepare.py --check
```

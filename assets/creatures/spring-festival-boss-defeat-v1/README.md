# 盘龙铜灯兽败退

盘龙铜灯兽在最后一击后从后坐、屈爪低伏过渡到合眼伏地。最后一帧灯腹转暗，红绳灯钮顺势下垂。四帧沿用道家 Q 版春节造型的铜爪、玉角、绢腹和原左前三分之四视角。

| 文件 | 画面与预览停留 |
| --- | --- |
| [defeat-01.png](defeat-01.png) | 最后一击后坐，95 毫秒 |
| [defeat-02.png](defeat-02.png) | 屈爪低伏，115 毫秒 |
| [defeat-03.png](defeat-03.png) | 闭眼落定，155 毫秒 |
| [defeat-04.png](defeat-04.png) | 灯腹熄光伏地，290 毫秒 |
| [defeat-atlas.png](defeat-atlas.png) | 768 × 768 RGBA，四个 384 × 384 格，从左到右、从上到下 |
| [静态对照](defeat-contact.png) · [单次预览](defeat-preview.apng) | 与旧站姿同地面线，原尺寸 APNG 播放 655 毫秒 |
| [清单](manifest.json) · [逐图参考](REFERENCE_IMAGES.md) | 导出、图集与原图切片坐标，文件哈希及工具证据 |

四张透明单帧都为 384 × 384 RGBA。脚底和原步行一致，左上原点 `(192, 361)`，底边坐标为排他边界，左下原点归一化为 `(0.5, 23/384)`。四张同倍率。上沿从 `y=19` 降至 `59`、`94`、`112`，用于保持伏低顺序。最后一帧保留完整可见的造型。

用于探险中首领的 `monster-defeated` 事件（`boss=true`）。接入时可在最后所在格铺一层一次性渲染，放完末帧后撤去。预览时长供离线目验，最终时序由接入时确定。

在项目根目录使用含 Pillow 的 Python 运行 `python -B assets/creatures/spring-festival-boss-defeat-v1/prepare.py --check`，可复验来源、透明脚底、轮廓逐帧下降、图集切片和 APNG 像素及时长。已做离线画面检查，待用户目验。

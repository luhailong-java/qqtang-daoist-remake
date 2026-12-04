# 春节加载进度条

两张透明 PNG 组成深玉凹槽与浅玉亮条。轨道的描金云头和朱砂嵌色沿用共用的新春控件画法。

| 游戏资源 | 尺寸 | 放置方式 |
| --- | --- | --- |
| `progress-track.png` | 384 × 48 RGBA | 作为底层。变宽时左右各保留 50 像素，中间水平伸缩。 |
| `progress-fill.png` | 304 × 12 RGBA | 叠在轨道左上坐标 `(40, 19)`。画满时宽度等于轨道宽度减 80 像素。根据实时进度从左向右显示相应宽度，0% 隐藏这一层。 |

百分比和状态提示由界面提供。静态拼图以浅绢和深玉作对照，两种轨道宽度分别展示 0%、25%、50%、75%、100%。对照图中的数字只用于审核。现有原生 `Loading.swf` 的制作记录位于主项目 `docs/NATIVE_LOADING_MOVIE_20261129.md`。

画面供目验。原始母图、切片、尺寸和摆放数据采用下面的可复验文件。使用已安装 Pillow 的 Python 在当前目录运行 `python -B prepare.py --check` 可独立核验所有导出、合成和真实图像输入。

[预览](progress-preview.png) · [交付清单](manifest.json) · [参考图](REFERENCE_IMAGES.md) · [轨道提示词](track-prompt-v1.txt) · [亮条提示词](fill-prompt-v1.txt)

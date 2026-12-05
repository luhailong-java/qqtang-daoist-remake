# 林冲对局淘汰四向过渡

为道家 Q 版林冲的对局淘汰补齐四向中间姿态。每向从已有战斗站姿沉肩屈膝，借同一把红缨枪支撑，随后接已有的单膝落地末帧。新帧的支撑靴与枪尾仍可辨认，向北保留背身，其余方向保留原有鼻尖与服饰朝向。

| 导出单帧 | 视角 | 图集左上位置 |
| --- | --- | --- |
| `elimination-mid-e.png` | E，面向屏幕右，枪在观者左侧 | `(0,0)` |
| `elimination-mid-n.png` | N，朝屏幕深处，枪在观者右侧 | `(256,0)` |
| `elimination-mid-w.png` | W，面向屏幕左，枪在观者左侧 | `(0,256)` |
| `elimination-mid-s.png` | S，朝观者沉身，枪在观者左侧 | `(256,256)` |

四张单帧均为 256×256 真透明 RGBA，`elimination-mid-atlas.png` 为 512×512 RGBA。地面轴从左上计量共用 `(128,224)`，对应左下原点归一坐标 `(0.5,0.125)`。`manifest.json` 记录每方向图源框、缩放与平移、枪握、支撑靴和枪尾的可见取样点及相对地面轴偏移。像素坐标从左上起算，向右和向下为正。

- [三相方向对照](direction-comparison.png) 依次列原站姿、新过渡、原单膝末帧，方便核对重心、枪侧和地面位置。
- [三相 APNG](elimination-motion-preview.apng) 同步播放四方向。演示时间为 320、180、600 毫秒，正式节拍由接入时确定。
- [可见握持点和支撑点](attachment-check.png) 标出四张新帧的地面轴、持枪握点、支撑靴与枪尾。

东、北与西、南分别使用一张 1774×887 原生透明母图，各次直接输入对应方向的两张首尾帧。原始图像请求、返回数据、加盖哈希的生成记录和[逐图参考](REFERENCE_IMAGES.md)均在本组。离线复验依赖四张站姿、四张淘汰末帧以及 `classics-hurt-directions-v1/prepare.py`。逐文件的路径和摘要保存在 `manifest.json`。

在仓库根目录使用含 Pillow 的 Python 重放检查。

```powershell
python -B assets/characters/classics-lin-chong-elimination-motion-v1/prepare.py --check
```

已核验原图、八张首尾参考、实际挂点、透明尺寸、图集回切及 APNG 三相。四向对照和挂点图已离线查看，用户目验待确认。

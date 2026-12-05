# 林冲胜利与落败中间姿态

以本项目《水浒传》林冲的道家 Q 版结算造型补两张中间姿态。胜利由举拳过渡到回收拳头，仍带笑意。落败时视线继续压低、眼睛半闭，空手从腿侧抬向腰间。三相预览复用同角色原有的头尾帧。持枪手始终在观众左侧，枪头、红缨、蓝底云纹衣和双脚支撑均能连续辨认。

| 文件 | 尺寸和用途 |
| --- | --- |
| `victory-mid.png` | 256×256 直通透明 RGBA，夹在 `victory-01.png` 和 `victory-02.png` 之间 |
| `defeat-mid.png` | 256×256 直通透明 RGBA，夹在 `defeat-01.png` 和 `defeat-02.png` 之间 |
| `result-mid-2x1.png` | 512×256 透明 RGBA，左胜利、右落败，两格都可无损裁回独立 PNG |
| `contact.png` | 标记首帧、中间姿态和终帧的静态接续对照 |
| `victory-preview.gif`、`defeat-preview.gif` | 含原有首尾帧的三相预览，分别循环检查持枪侧和双脚位置 |
| `master-v1.png` | 1774×887 透明 RGBA 原图，保留工具返回的字节 |

两张单帧的脚底排序轴同为左上坐标 `(128,224)`，换成从左下起算的归一化坐标为 `(0.5,0.125)`。图集矩形用左上坐标 `x, y, width, height` 表示。切片区、原稿缩放、预览首尾帧及其 SHA-256 见 `manifest.json`。GIF 每相 260、220、720 毫秒为离线比对设置，上线时间由接入时确定。

原图旁的 `master-v1.png.generation.json` 保存来源哈希，`prompt-v1.txt`、`submission-v1.json` 和 `result-v1.json` 保存实参和返回元数据。`REFERENCE_IMAGES.md` 按输出列出本次参考。保留项目内的 `classics-result-poses-v1/lin-chong` 头尾四帧和 `classics-hurt-directions-v1/prepare.py` 公共归轴脚本，恢复后可重放导出检查。

可在仓库根目录使用项目的 Python 3 与 Pillow 重放检查。

```powershell
python -B assets/characters/classics-lin-chong-result-transitions-v1/prepare.py --check
```

两张透明图、双脚位置、图集回切、四张输入哈希和两条 GIF 的三相顺序已离线检查。人物表情与握拳落点已对照 `contact.png` 初验，等用户目验确认。

# 稀疏粒子与散落幻影

30 款原生幻影的个别阶段需要把主图拆成小颗粒。散落位置沿用原帧各独立区域的范围，颗粒采用同编号原创画稿裁片，分别绘制缩放、高光和亮度。成图保持原始透明峰值与粒子面积范围，按原动作节拍排列。

[逐款画稿与散落位置](render-evidence.json) · [原生尺寸预览](preview/01.png) · [装配清单](manifest.json) · [隔离复验](fixture-receipt.json)

实际触发和层叠待实机验收。在仓库根目录使用含 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-catalog-afterimages-motion-v1/prepare.py --scatter-fragments --check --fixture
```

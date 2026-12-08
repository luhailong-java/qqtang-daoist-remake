# 特殊衣装的原生适配

28 套衣装通过四向原生站走装配，共 56 条路径。展示人偶只裁出衣服，武器道具占满商品画面的款式单独取躯干。领巾、鱼尾、披衣和大型肩甲按原生显示窗选择上身或下摆的实际使用区，保留各款颜色、描线及纹饰。

30 款候选仍需逐向处理。验收记录列出每件首次未达到轮廓标准的动作位置。固定源包隔离副本已通过装配、重复应用与恢复，实际换装和走路节拍待实机验收。

[逐款原画和四向用途](ORIGINAL_ART.md) · [裁框、轮廓与挂点](render-evidence.json) · [装配清单](manifest.json) · [隔离装配与恢复](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-catalog-shaped-costumes-v1/prepare.py --check --fixture
```

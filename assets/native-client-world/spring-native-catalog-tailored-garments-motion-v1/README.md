# 按原生衣窗补配的商城衣装

15 件衣装按同编号原画裁出游戏实际显示的肩、躯干和下摆，针对方向选择保留主体最多的画幅。保留原有原点、透明编码、复帧与镜像，逐件记录使用的裁框和两档轮廓测量。

[逐件原画与叠放预览](render-evidence.json) · [原生安装清单](manifest.json) · [隔离安装及恢复回执](fixture-receipt.json)

实机换装与播放节拍待验。仓库根目录使用具有 Pillow 的 Python 重建复验。

```powershell
python -B assets/native-client-world/spring-native-catalog-jerseys-motion-v1/prepare.py --retarget-regions --check --fixture
```

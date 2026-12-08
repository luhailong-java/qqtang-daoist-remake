# 商城衣装站走扩充

91 件原创衣装通过原生站走轮廓与图层检查。每件采用商城同编号的自有原画，按方向、挂点和帧窗导出，保留原有镜像、帧位置及编码。衣装背向使用自身布纹收掉前襟上的特征，保留同件的衣摆、肩甲和色泽。

[逐款原画与四向预览](render-evidence.json) · [安装清单](manifest.json) · [隔离安装、重复运行和恢复回执](fixture-receipt.json)

原生尺寸合成已检查。另有 37 件的造型需按对应方向补画，位置和原因列在逐款证据中。实际穿戴与实时节拍待验。仓库根目录使用带 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-catalog-jerseys-motion-v1/prepare.py --catalog --check --fixture
```

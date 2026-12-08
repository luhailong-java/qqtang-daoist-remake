# 桂花宽檐帽和紫桃绢蝶发箍的原生站走

桂花宽檐帽的北向用同幅原创画稿重新配出圆帽顶、织纹帽檐和花簇，六个北向帧统一从帽顶对齐。紫桃绢蝶发箍的两侧使用收窄的侧耳与长绢尾，正面保留玉扣，后视展开绢尾。

| 物品 | 实际原画 | 原生叠放 |
| --- | --- | --- |
| 2260 桂花野绢宽檐帽 | [原创宽檐帽](../../native-client-ui/cap-extra-v1/painted-cells/class-176.png) | [四向站走](2260/native-contact.png) |
| 4239 紫桃绢蝶发箍 | [原创绢蝶发箍](../../native-client-ui/cap-extra-v1/painted-cells/class-311.png) | [四向站走](4239/native-contact.png) |

两件的 4 条原生站走路径和 96 个非空帧位通过隔离试装、读回、再次应用和逐字节恢复。保留帧窗、偏移、颜色编码、复帧和镜像。林冲、关羽和赵云的 Alpha 32／128 叠放未增加面部覆盖，保留原有帽发接触。青云练球软帽的后檐仍需独立处理。实机换装和节拍待走查。 [安装清单](spring-native-caps-side-margin-v1-loose-transaction/manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

从仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-caps-side-margin-v1/prepare.py --check --fixture
```

# 六件竞技帽饰的后向与玻璃效果

练球软帽用同幅原画重排北向帽檐与缎边，并按原生帽发挂点调整后冠位置。玻罩保留原画的金属底托，用半透明玻面和随步态移动的反光露出眼睛。绒角帽、青玉鱼鳍盔、青铜潜水盔和羽冠各补独立后片。

| 物品 | 实际原画 | 原生站走叠放 |
| --- | --- | --- |
| 2699 练球软帽 | [软帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-226.png) | [四向叠放](2699/native-contact.png) |
| 3900 飞行玻罩 | [玻罩原画](../../native-client-ui/cap-extra-v1/painted-cells/class-277.png) | [四向叠放](3900/native-contact.png) |
| 286 绒角帽 | [绒角帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-006.png) | [四向叠放](286/native-contact.png) |
| 1083 青玉鱼鳍盔 | [鱼鳍盔原画](../../native-client-ui/cap-extra-v1/painted-cells/class-018.png) | [四向叠放](1083/native-contact.png) |
| 1086 青铜潜水盔 | [潜水盔原画](../../items/hats/seaside-festival-f/1086-bronze-cloud-diving-helmet.png) | [四向叠放](1086/native-contact.png) |
| 1221 羽冠 | [羽冠原画](../../native-client-ui/cap-extra-v1/painted-cells/class-036.png) | [四向叠放](1221/native-contact.png) |

本批 12 条站走资源、288 个非空帧位。帧窗、偏移、颜色编码、复帧和镜像均与原生登记一致。林冲、关羽和赵云的 1,728 项 Alpha 32／128 帽发叠放保持原有接触，面部覆盖没有增加。隔离预检、应用、逐字节读回、重复应用和还原均已通过。1192 刺绣头冠的前后别名共用一帧，现有双穗仍需调整。实机换装和步态节拍待走查。[安装清单](overlay/manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json)

从仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-festival-caps-mount-calibration-v1/prepare.py --check --fixture
```

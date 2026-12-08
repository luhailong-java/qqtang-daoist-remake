# 十二件面罩和兜帽的侧后向站走

原画里的眼带、下颌绢片、羽饰、侧角及卷发各自按原生挂点转向。兜帽和缠布保留对应的布纹与轮廓，后向补齐合拢的披布和缠带。所有像素使用本件同编号原创画稿重排。

| 物品 | 实际原画 | 原生四向站走 |
| --- | --- | --- |
| 1228 锦边绢面罩 | [绢面罩原画](../../native-client-ui/cap-extra-v1/painted-cells/class-073.png) | [叠放](1228/native-contact.png) |
| 1235 孔雀羽面罩 | [孔雀羽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-001.png) | [叠放](1235/native-contact.png) |
| 1297 青玉兽面 | [兽面原画](../../native-client-ui/cap-extra-v1/painted-cells/class-049.png) | [叠放](1297/native-contact.png) |
| 1528 白玉角面 | [角面原画](../../native-client-ui/cap-extra-v1/painted-cells/class-068.png) | [叠放](1528/native-contact.png) |
| 1530 年节狮头 | [狮头原画](../../native-client-ui/cap-extra-v1/painted-cells/class-071.png) | [叠放](1530/native-contact.png) |
| 1727 卷鬃狮帽 | [狮帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-103.png) | [叠放](1727/native-contact.png) |
| 1729 紫金双钳头饰 | [双钳头饰原画](../../native-client-ui/cap-extra-v1/painted-cells/class-105.png) | [叠放](1729/native-contact.png) |
| 2252 紫扣绒兜帽 | [绒兜帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-170.png) | [叠放](2252/native-contact.png) |
| 2253 云纹披帽 | [披帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-171.png) | [叠放](2253/native-contact.png) |
| 2487 藤纹面甲 | [面甲原画](../../native-client-ui/cap-extra-v1/painted-cells/class-207.png) | [叠放](2487/native-contact.png) |
| 2578 红卷笑面 | [笑面原画](../../native-client-ui/cap-extra-v1/painted-cells/class-003.png) | [叠放](2578/native-contact.png) |
| 3944 符扣缠布帽 | [缠布帽原画](../../native-client-ui/cap-extra-v1/painted-cells/class-285.png) | [叠放](3944/native-contact.png) |

24 条原生站走资源、576 个非空帧位。原生帧窗、偏移、颜色编码、复帧和镜像保留。林冲、关羽和赵云通过 3,456 项 Alpha 32／128 面部遮挡和帽发接触检查，隔离预检、应用、读回、重复应用和还原均通过。实机换装与步态节拍待走查。[安装清单](overlay/manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json)

从仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-festival-caps-mask-turns-v1/prepare.py --check --fixture
```

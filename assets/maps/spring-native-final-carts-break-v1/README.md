# 推箱关卡道具动作

载货手车、红玉机关和绸带礼盒各补两帧爆毁。红玉机关另外补齐四帧触发反馈。三件道具在九张推箱地图共有 67 个放置点。

| 道具 | 帧图 | 用途 |
| --- | --- | --- |
| 14110 载货手车 | [第 1 帧](14110/die-00.png) · [第 2 帧](14110/die-01.png) | 木板先裂开。下一帧上板甩开，下板、车架和烟管落回原有底座范围。 |
| 14115 红玉机关 | [第 1 帧](14115/die-00.png) · [第 2 帧](14115/die-01.png) | 铜圈出现裂纹。下一帧底盘和承托红玉钮的上盖分开。 |
| 14115 红玉机关触发 | [初始](14115/trigger-00.png) · [弹起](14115/trigger-01.png) · [回位](14115/trigger-02.png) · [压下](14115/trigger-03.png) | 红玉钮随机关伸缩，初始和回位使用原有原创站姿。 |
| 14122 绸带礼盒 | [第 1 帧](14122/die-00.png) · [第 2 帧](14122/die-01.png) | 礼盒先出现断角、碎屑。下一帧盒盖与蝴蝶结散开。 |

[爆毁母稿](cart-small-master.png)沿用[三件道具的原创站姿](../spring-native-final-box-breaks-v1/approved-box-stand-contact.png)和[同关卡轨道车的原创断裂画法](../spring-native-rail-and-season-breaks-v1/rail-cutout-master.png)。首帧的少量碎屑使用[同批原创碎件](../spring-native-rail-and-season-breaks-v1/debris-master.png)。[爆毁生成记录](cart-small-master.png.generation.json)保存了实际输入和用途。

[机关触发母稿](seal-trigger-master.png)以[红玉机关原画](../box/pieces/14115-red-pushbutton.png)为输入，绘制弹起和压下两帧。[机关生成记录](seal-trigger-master.png.generation.json)保存了实际输入和用途。两次生成由宿主管理，工具实际型号及画质档位未披露。

[原生导出拼图](native-contact.png)按资源槽绘制。[逐帧尺寸、遮罩及位移记录](art-evidence.json)记录固定源和读回的边界、覆盖像素及地图放置点。四条资源保持原生帧尺寸、偏移和非像素字节，读回边界最大差 1 像素，覆盖量最大差 11.60%。红玉机关的原生注册记录含 `imageID=14115` 和 `canDoSpecial=6`，归档内另有同编号四帧触发槽。触发时机以客户端实测为准。

[安装夹具验收](final-carts-break-fixture-v1/fixture-receipt.json)通过安装预检、读回、重复安装和还原。

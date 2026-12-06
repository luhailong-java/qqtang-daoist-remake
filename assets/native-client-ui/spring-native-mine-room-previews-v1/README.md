# 六张原生矿洞房间缩略图

六张房间选图按固定地图布局逐格组合 19 种已安装并读回的原创站立图元，保留地图在原生选图尺寸下的通路、构造和障碍布局。[原尺寸总览](contact-1.png)

| 原生选图资源 | 解码图与地图用途 |
| --- | --- |
| `map/mine09_8.img` | [矿洞 09](decoded/mine09_8.png)，房间选图矿洞 09 |
| `map/mine11_8.img` | [矿洞 11](decoded/mine11_8.png)，房间选图矿洞 11 |
| `map/mine13_8.img` | [矿洞 13](decoded/mine13_8.png)，房间选图矿洞 13 |
| `map/mine14_8.img` | [矿洞 14](decoded/mine14_8.png)，房间选图矿洞 14 |
| `map/mine17_8.img` | [矿洞 17](decoded/mine17_8.png)，房间选图矿洞 17 |
| `map/mine26_8.img` | [矿洞 26](decoded/mine26_8.png)，房间选图矿洞 26 |

[几何与原画来源](source-geometry.json)逐图记录实际地图、站立图元、原画文件和安装清单。[站立图元读回](standing-readback.json)保存生成这批缩略图所用的源图散列及读回证明。六张图沿用已完成房间选图的构图、原生偏移和颜色校验方法，无新生图调用。

固定客户端中的六个原缩略图和六张原生地图在制作时通过字节核对。DIMG 保留固定帧头、版本、尺寸、色彩模式和偏移。[安装清单](manifest.json)与[源合同](source-contract.json)记录逐项散列。[隔离夹具](fixture-receipt.json)通过安装、重复应用与恢复，期间目录、地图和不可执行占位文件均逐字节保持。

在仓库根目录运行 `python -B assets/native-client-ui/spring-native-mine-room-previews-v1/prepare.py --check --verify-source --fixture` 可复验来源、原生编码和隔离安装。选图窗口的实机显示待验收。

# 朱风云带冠与晴翎晨冠的原生站走

两件帽子沿用项目已有的朱翎、晴蓝织带、象牙羽片和金镶宝石设计，并用内置图片工具补侧、背、正三个方向的冠体和轻摆。左侧沿用原生镜像。 [朱风云带冠原画](40/master.png) · [实际提示词](40/prompt.txt) · [晴翎晨冠原画](41/master.png) · [实际提示词](41/prompt.txt)

| 道具 | 原生路径 | 非空帧位 |
| --- | --- | ---: |
| 40 朱风云带冠 | `object/cap/cap12_stand.img`、`object/cap/cap12_walk.img` | 48 |
| 41 晴翎晨冠 | `object/cap/cap13_stand.img`、`object/cap/cap13_walk.img` | 48 |

两件帽子各保留四向六拍、原生帧窗和偏移、像素模式、左右镜像、逐帧复用和非像素字节。固定客户端的二进制资源表将帽子归为类型 8。编译图层配置与文本配置逐向相符，帽层位于发层和面部层上方。两顶帽子的固定路径只登记站立、行走两个帽体文件，合成时由帽子透明度遮住对应发层区域。 [帽层路由及固定帧窗](source-geometry.json)

对林冲、关羽、赵云的 288 组站走叠放做静态核对。帽子均接在发层上，Alpha 32 和 Alpha 128 两档均未新增面部交叠。实机换装和动画节奏待验收。 [原生叠放预览](native-contact.png) · [逐帧挂点和藏发证据](render-evidence.json)

指定客户端的四条松散路径及编译图层配置已通过只读核验。隔离副本的预检、换装、字节读回、重装和原位恢复均通过。 [可安装清单](sun-dawn-cap-loose-overlay-v1/manifest.json) · [隔离回执](sun-dawn-cap-loose-overlay-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-sun-dawn-cap-motion-v1/prepare.py --check
```

附加 `--verify-source --fixture` 可用固定归档重跑隔离安装。附加 `--verify-client <目录>` 可只读核对指定客户端的帽子路径及编译图层排序。

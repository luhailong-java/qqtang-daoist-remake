# 桃锦绢冠与绛罗云檐帽的原生站走

两顶帽子延续项目背包原画。桃锦绢冠保留浅粉多层绢瓣和露珠，绛罗云檐帽保留绛红丝檐、金绣云纹和两侧软带。用项目画稿作参考，分别补绘侧、背、正三面和各自的轻摆相位。另一侧沿用原生镜像。 [桃锦绢冠原画](37/master.png) · [提示词](37/prompt.txt) · [绛罗云檐帽原画](43/master.png) · [提示词](43/prompt.txt)

| 道具 | 原生路径 | 非空帧位 |
| --- | --- | ---: |
| 37 桃锦绢冠 | `object/cap/cap9_stand.img`、`object/cap/cap9_walk.img` | 48 |
| 43 绛罗云檐帽 | `object/cap/cap15_stand.img`、`object/cap/cap15_walk.img` | 48 |

每件保留原生四向六拍，站立与行走沿用各自原生文件并保持两者字节相同。帧窗、带符号偏移、像素模式、镜像、复用和非像素字节均按固定归档逐项核验。固定客户端将帽子归为类型 8，帽层叠在发层和面部之上，两件的发层遮挡由帽体透明度决定。 [编译图层和原生帧窗](source-geometry.json)

以林冲、关羽和赵云的原生图层合成 288 组站走样本。每帧帽体贴合发层，Alpha 32 和 Alpha 128 两档均没有比固定帽图增加面部覆盖。实机换装和动画节奏待验收。 [原生尺寸叠放预览](native-contact.png) · [逐帧挂点与遮挡数据](render-evidence.json)

隔离目录通过预检、安装、逐路径校验字节、再次安装和原字节恢复。指定客户端的四条路径及编译图层配置通过只读核验。 [安装清单](petal-wine-cap-loose-overlay-v1/manifest.json) · [源路径校验](petal-wine-cap-loose-overlay-v1/source-contract.json) · [隔离回执](petal-wine-cap-loose-overlay-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-petal-wine-cap-motion-v1/prepare.py --check
```

附加 `--verify-source --fixture` 可从固定归档重跑隔离安装。附加 `--verify-client <目录>` 可只读核对指定客户端的帽子路径及编译图层排序。

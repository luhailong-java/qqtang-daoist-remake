# 角色衣装的原生局部染色层

原生角色精灵先绘制普通衣装，再绘制同坐标、同方向、同帧位的染色平面。只有非负色号且存在配套资源时才载入染色平面。此前部分平面使用了整人灰度图，会盖过原来的面部、衣装细节和手持道具。此批重新导出其余 76 个默认衣装动作的局部染色平面，和 19 个已完成的局部平面合为固定包存在的 95 条普通染色动作。固定包的另外五个退场染色路径缺席。 [加载和绘制证据](native-dye-draw-evidence.json) · [彩色原画和修正前哈希](authored-inputs.json)

裁选冠巾、衣纹与原生可容纳的服饰边缘。每个输出保留原始帧窗、偏移、方向数、RGB565 及透明格式、复帧关系和空位。所有出图帧的 A32 区域限于对应彩色画稿的同坐标轮廓。安装清单记录当前已装版本与固定未改版本的两个独立哈希，安装时使用当前已装版本核验。对照表展示原创底画、局部平面和蓝色示例叠放。 [各角色染色叠放示例](native-color-application-contact.png) · [关羽胜利染层](guan-yu/win/contact.png) · [赵云机关反应染层](zhao-yun/trigger/contact.png) · [铁扇公主机关反应染层](tie-shan-gong-zhu/trigger/contact.png)

固定包和装配包副本已分别复验回滚、重复安装、逐字节恢复与未选资源。实机色值选择、实际画面和动画节奏待验收。 [固定包夹具](classics-cloth-dye-layer-refinement-stock-v1/fixture-receipt.json) · [装配包夹具](classics-cloth-dye-layer-refinement-install-overlay-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-cloth-dye-layer-refinement-v1/prepare.py --check --fixture
```

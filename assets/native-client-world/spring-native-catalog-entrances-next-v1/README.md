# 十二款灵葫商城入场动画

每款沿用已装入商城的同编号原创原画。另为入场绘制各自的运动层，按原生帧位安排大小、位置、方向和显隐。

| 道具 | 实际原画 | 原生回放 |
| --- | --- | --- |
| 18 铺展彩绶 | [原画](../../native-client-ui/entrance-trail-extra-v1/painted-cells/class-005.png) | [6 位](7/motion.apng) |
| 1040 拂风玫瓣 | [原画](../../native-client-ui/entrance-trail-extra-v1/painted-cells/class-008.png) | [12 位](11/motion.apng) |
| 1041 桃玉心雨 | [原画](../../native-client-ui/entrance-trail-extra-v1/painted-cells/class-009.png) | [12 位](12/motion.apng) |
| 1112 雷云掠海 | [原画](../../native-client-ui/entrance-trail-extra-v1/painted-cells/class-010.png) | [11 位](14/motion.apng) |
| 1163 三簇金烟花 | [原画](../../native-client-ui/entrance-trail-extra-v1/painted-cells/class-012.png) | [17 位](18/motion.apng) |
| 1275 绣金晚宴车 | [原画](../../native-client-ui/entrance-trail-extra-v1/painted-cells/class-016.png) | [6 位](24/motion.apng) |
| 1427 玉璧开财 | [原画](../../native-client-ui/entrance-trail-extra-v1/painted-cells/class-020.png) | [12 位](28/motion.apng) |
| 1567 桃猪列队 | [原画](../../native-client-ui/entrance-trail-extra-v1/painted-cells/class-022.png) | [9 位](30/motion.apng) |
| 2413 迎春醒狮 | [原画](../../native-client-ui/entrance-trail-extra-v1/painted-cells/class-036.png) | [10 位](48/motion.apng) |
| 4179 升云金龙 | [原画](../../native-client-ui/entrance-trail-extra-v1/painted-cells/class-064.png) | [9 位](79/motion.apng) |
| 4380 双鹿过灯 | [原画](../../native-client-ui/entrance-trail-extra-v1/painted-cells/class-066.png) | [8 位](81/motion.apng) |
| 4381 彩筒放纸 | [原画](../../native-client-ui/entrance-trail-extra-v1/painted-cells/class-067.png) | [10 位](82/motion.apng) |

12 条单向路径、122 个帧位均核对了原生窗框和坐标、最高与最低透明度、精确复帧及 RGB565/A32 格式。维持彩绶的 99 × 99 声明画布。进场定格、运动相位与轨迹使用自己的画素。APNG 固定为每帧 100 毫秒，仅供逐相检查。实际入房触发和原生时间轴待实机验收。 [逐项图源和路由](overlay/art-evidence.json) · [安装清单](overlay/manifest.json)

隔离试装、读回、重复应用和逐字节恢复通过。在仓库根目录使用具有 Pillow 的 Python 复验。 [隔离试装](overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-catalog-entrances-next-v1/prepare.py --check
```

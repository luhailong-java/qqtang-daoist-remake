# 矿洞驿牌与青玉地毯

| 图元 | 原生用途和逐图位置 |
| --- | --- |
| 4007 | [矿洞驿牌](4007/native-00.png)，39×63。加厚木身和镐头，保留云纹、青玉环、红穗与浅石底座。16 张留存地图有 47 处摆放。 |
| 4030 | [地毯左上角](4030/native-00.png) |
| 4032 | [地毯上沿](4032/native-00.png) |
| 4033 | [地毯右上角](4033/native-00.png) |
| 4034 | [地毯左沿](4034/native-00.png) |
| 4036 | [地毯右沿](4036/native-00.png) |
| 4037 | [地毯左下角](4037/native-00.png) |
| 4038 | [地毯下沿](4038/native-00.png) |
| 4039 | [地毯右下角](4039/native-00.png) |

驿牌由内置图像工具生成，实际传入本项目的[原驿牌](../mine/pieces/4007-mine-v1.png)、[晶盾](../mine/pieces/4052-mine-v1.png)和[炉盆](../mine/pieces/4072-mine-v1.png)。原生窗内的裁切、尺寸、透明覆盖及来源链见[逐图记录](source-geometry.json)、[母图](mine-waypost-master.png)和[母图生成回执](mine-waypost-master.png.generation.json)。宿主未披露本次实际模型和画质参数。

八个地毯边角在六张探险地图有 721 处摆放。沿用原版原创边饰，在已接入的原创 4035 矿洞布面上完成配色和边缘衔接，并核对已接入的 4031 菱纹插片。原生读回的 4,260 处同纹接点边缘像素完全相等。菱纹插片的常用混合接点沿用 4031 与 4035 之间已有的颜色差。地图 `pve06_8` 的两处特殊端点保留既有摆法，金线按朝向收尾。 [原生比例拼接预览](native-review.png)

在仓库根目录运行 `python -B assets/maps/spring-native-mine-objects-v1/prepare.py --check --fixture`。夹具核对九条有效路径、写入、重复安装和精确恢复，原生运行观感由用户验收。 [隔离回执](mine-objects-fixture-overlay-v1/fixture-receipt.json)

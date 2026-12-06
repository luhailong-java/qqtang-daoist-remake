# 云庭法袍和曜日符鳞甲的原生佩戴动作

| 装备 | 路径编号 | 原生动作预览 |
| --- | ---: | --- |
| 1194 云庭法袍 | cladorn35 | [赤金肩甲、蓝袖和玉带](coat/native-contact.png) |
| 1453 曜日符鳞甲 | cladorn62 | [金鳞肩甲、符面和腰甲](gold/native-contact.png) |

这两件装备的原生站立和行走各有 24 个帧位。四组视向保留源包的左右镜像、正背向循环复用、声明画布和偏移。每套分别以项目同编号的库存图为参考，通过内置图像工具重画侧向与正面的三张关键姿。小幅衣摆和肩甲摆动接续关键姿。法袍正视在袖口以下收束，金甲重建低透明度的暖色边沿。 [源帧和配装证据](source-geometry.json) · [导出清单](manifest.json) · [两档透明度读回](render-evidence.json)

两幅透明母图分别记录实际参考图和提交提示词。宿主未披露本轮实际模型或画质。所有 96 个安装帧位保留原生帧头、透明模式、独立画面及重复画面的关系，两档透明边界偏差至多 1 像素、相对面积偏差不超过 12%。实时节奏、穿戴时的衣领与角色叠放待实机验收。 [法袍生成记录](coat-master.png.generation.json) · [符鳞甲生成记录](gold-master.png.generation.json)

在仓库根目录运行 `python -B assets/native-client-world/spring-native-body-adornment-motion-v1/prepare.py --check`，可从原创画稿复验导出。附加 `--verify-source` 核对固定原生包，附加 `--verify-client <目录>` 核对指定客户端中两件装备的四条原生路径。

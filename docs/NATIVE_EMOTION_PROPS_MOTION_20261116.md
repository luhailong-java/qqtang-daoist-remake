# 道家 Q 版道具表情原生候选（11件/35位）

11件资源的35个原位均已导出；32个独立绘制相位来自五张实际生成母图。104位1复用位0，125/126位1各复用本件位0，保留原offset摆动。其他独立源像素状态在原生解码后仍独立，未用同一静图充数。

转换每个动作家族使用共同等比scale和共同注册，保留完整RGBA切片与所有分离附件。所有实际Alpha≥8沟槽通过；源frame尺寸/偏移/模式/顺序和全部非像素字节保留。任何Alpha≥8像素裁切都拒绝导出；低Alpha1–7外围裁切按每位operation记录。

115末位保留18×5原尺寸、offset[2,14]，只显示下降后的两组小碎片。124使用raw-frame局部注册，125/126直接复用原生像素，保留源offset的1px上下摆动。

本批加入前28件/28位后，第一组39个符号/63位已具原生候选；全部聊天表情仍余129件/529位。该覆盖统计不是用户视觉、时序、运行或整款美术验收。

| 编号 | 原位 | 自有独立像素 |
| --- | ---: | ---: |
| 099 | 2 | 2 |
| 101 | 4 | 4 |
| 104 | 5 | 4 |
| 107 | 4 | 4 |
| 108 | 4 | 4 |
| 114 | 2 | 2 |
| 115 | 6 | 6 |
| 124 | 2 | 2 |
| 125 | 2 | 1 |
| 126 | 2 | 1 |
| 127 | 2 | 2 |

浅深底原生1倍/4倍预览：

- [['099', '101', '104']](../assets/native-client-ui/emotion-props-motion-v1/contact-native-light-dark-light-cake-sword.png)
- [['107', '108', '114', '115']](../assets/native-client-ui/emotion-props-motion-v1/contact-native-light-dark-gas-steam-hearts.png)
- [['124', '125', '126', '127']](../assets/native-client-ui/emotion-props-motion-v1/contact-native-light-dark-gestures.png)

裁切统计：Alpha≥8裁切0像素；低Alpha1–7外围裁切283像素。原始母图及完整RGBA格均保留，未抬高8阈值或删除离散附件。

本批来源记录包含7份真实生成/编辑记录，所报告调用数合计7；转换器本身不调用模型。实际型号与质量未披露时保持null。

原始v1两图失败记录保留；后续通过内置图像工具实际修图，选用v2，未用代码抠背景。原始失败沟槽逐项如下，阈值仍为Alpha≥8：

| 原始文件 | 轴/边界 | 最大Alpha | Alpha≥8像素 |
| --- | --- | ---: | ---: |
| assets/native-client-ui/emotion-props-motion-v1/mother-light-cake-v1.png | x=0 | 70 | 1272 |
| assets/native-client-ui/emotion-props-motion-v1/mother-light-cake-v1.png | x=1024 | 10 | 182 |
| assets/native-client-ui/emotion-props-motion-v1/mother-light-cake-v1.png | x=1536 | 11 | 109 |
| assets/native-client-ui/emotion-props-motion-v1/mother-light-cake-v1.png | y=0 | 51 | 830 |
| assets/native-client-ui/emotion-props-motion-v1/mother-light-cake-v1.png | y=1024 | 9 | 18 |
| assets/native-client-ui/emotion-props-motion-v1/mother-gas-steam-v1.png | y=0 | 89 | 502 |
| assets/native-client-ui/emotion-props-motion-v1/mother-gas-steam-v1.png | y=443 | 9 | 46 |

选择后的light-cake/gas-steam v2所有名义沟槽最大Alpha≤1；其余三张v1最大Alpha≤2。

原帧时长、fps、循环和运行分支仍未知；sourceFrameDurationMs为null。预览的26×26检查坐标不是已证实的运行裁窗。实际安装以交付回执为准，用户视觉、运行、完整UI与整款美术标记仍为false。

重放：`scripts/build-native-emotion-props-motion.py --check`，不写文件。

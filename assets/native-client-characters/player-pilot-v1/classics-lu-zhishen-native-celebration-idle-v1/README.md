# 鲁智深原生待机和胜利动作

鲁智深的待机由平视、眨眼、收气和回正四张原创画面构成，胜利以抱拳、开掌和双袖回收七张画面表现武僧行礼。角色沿用光头、浓髯、木珠、青玉披肩、淡金袖和红绦的原生行走造型。胜利帧保持脸部宽度 31 像素，由袖口和手边的小亮片承担不同原生窗口的宽度变化，脚底落在同一原生基线上。 [待机原生预览](wait/native-contact.png) · [胜利原生预览](win/native-contact.png)

固定客户端核对确认角色 11 使用私有全身衣层。原生动作槽的非零配置值分别为 11106 和 11104，对应资源为 `cloth11101_wait.img` 和 `cloth11101_win.img`。待机 6 帧、胜利 11 帧完整保留原始帧头、窗口、偏移和重复顺序。两档透明边界偏差最多 0 像素，分别最大面积偏差 10.77% 和 9.66%。 [动作路由证据](../classics-native-cloth-action-routing-v1/README.md) · [帧窗与来源](source-geometry.json) · [逐帧读回](render-evidence.json)

两个动作分别由内置图像工具制作。每次都实际附入项目的鲁智深人物原画和对应角色行走母图。生成回执保留输入和提示词，宿主未披露实际模型或画质参数。 [待机生成记录](wait-master.png.generation.json) · [胜利生成记录](win-master.png.generation.json)

运行 `python -B assets/native-client-characters/player-pilot-v1/classics-lu-zhishen-native-celebration-idle-v1/prepare.py --check` 可离线核对交付。附加 `--verify-source` 可复验证据与固定原生包，附加 `--verify-client <目录>` 可检查指定客户端实际配置和包路径。原生显示节奏和实机观感待验收。

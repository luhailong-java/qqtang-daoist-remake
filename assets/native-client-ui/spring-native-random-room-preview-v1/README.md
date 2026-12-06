# 随机地图原生选择缩略图

[rand.png](rand.png) 是房间选图的随机地图卡，也是原生选图预览控件的初始和回退图。中央玉金骰沿用已接入的玩法徽章。背景四格分别取自城镇、雪地、田野和矿洞的已接入原创缩略图，反映随机地图会选取不同场景。逐图输入路径和散列见[清单](manifest.json)。

原生目录的选择项 0 使用 `map/rand.img`。固定源中的图像为完全不透明的 150×125 RGB565+A5，本图按相同窗口编码并保留原始头和长度。房间控件的初始 `preview`、分类切换后和随机分类双击均引用同一资源。注册表中的随机条目无对应 `rand.map` 文件。[源合同](source-contract.json)

运行 `python -B assets/native-client-ui/spring-native-random-room-preview-v1/prepare.py --check --fixture` 可复验合成来源、解码和隔离安装。隔离安装、重复应用与恢复均通过，选图目录和占位程序的字节保持一致。[隔离验收](fixture-receipt.json)

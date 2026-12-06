# 原生聊天房间场景

十张原创场景替换聊天房间的可选大背景。画面涵盖客栈、包铺、演武厅、沙港、云轨游园、迎春庭、球场、花庭、茶居和松径。建筑集中在上方，装饰留在两侧，中央铺地为房间角色保留整块活动空间。画面由已装入的自有地砖、建筑和道具重新构图。 [十款场景预览](native-contact.png) · [安装清单](manifest.json)

左右选择按钮通往 `setChatBackground`，同一个背景编号分别传给小图预览和大背景。大背景使用 `object/chatBg/chat0_stand.img` 至 `chat9_stand.img`，房间控件矩形为 `(11, 62, 491, 426)`。聊天消息控件单独从 `(7, 478)` 开始。已对照原包和实际客户端的静态字节码，核验两次 `Win_SetImg`、两处按钮调用及对应矩形。 [界面动作证据](state-action-evidence.json) · [实际客户端安装前核验](client-preflight.json)

十张大背景均保留原有 491×426 单帧全不透明 BGRA 格式、帧头和偏移。编码后读回逐像素一致。来源清单记录原包、安装收据和所用原创图元。 [资源格式与画稿来源](source-contract.json)

从仓库根目录运行 `python -B assets/native-client-ui/spring-native-chat-room-scenery-v1/prepare.py --check` 可逐字节复验本批。安装前可附加 `--verify-client <客户端目录>` 复验目标仍为原图及房间静态动作。房间切换、席位叠放与颜色表现待安装后实机验收。

10 套背景已装入指定客户端，完整帧与包索引已读回。无固定归档时可运行 `python -B assets/native-client-ui/spring-native-chat-room-scenery-v1/check-delivery.py`，使用交付画稿重新合成并逐像素比较全部场景。 [安装回执](../../maps/spring-native-adventure-chat-continuation-v1/installation-receipt.json)

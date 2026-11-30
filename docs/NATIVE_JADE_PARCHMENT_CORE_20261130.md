# 《灵葫大作战》玉绢房间与商城底图

本批完成房间与商城的两张 800×600 自有底图。房间的主要区域改为细纹米色纸绢、淡金雕花边和较安静的远景。聊天与地图区保留低对比玉纹底，八支队伍使用有字母区分的柔和色签。商城采用同一套外框和纸面，十五个格子以浅玉为主，窄深玉条预留浅色数量文字的对比度。列表、人物、商品与数量留给各自控件显示。

两张图依照现有自有底图的主要区域坐标装配。纸绢框采用九切，背景保留本项目仙境原图并降低亮度与饱和度。楷体只用于绘入已有的固定文字。字号与动态文字叠加仍需实际画面验收。

- [明底前后对比](../assets/native-client-ui/jade-parchment-core-v1/contacts/room-shop-light.png)
- [暗底前后对比](../assets/native-client-ui/jade-parchment-core-v1/contacts/room-shop-dark.png)
- [逐图参考与拼图成员绝对路径](../assets/native-client-ui/jade-parchment-core-v1/REFERENCE_IMAGES.md)
- [原生容器清单](../assets/native-client-ui/jade-parchment-core-v1/manifest.json)
- [独立解码记录与坐标](../assets/native-client-ui/jade-parchment-core-v1/verification.json)

两张图均为 800×600、原点 `[0,0]`、单帧 Mode8、整图不透明。归档中对应资源仅用于确认容器。构建保留完整 68 字节原头，以独立 BGRA 读取方式逐像素比对新成图和格式模块读回。两份新图的原生 `.img` 候选已导出，安装和动态控件的实机验收待完成。

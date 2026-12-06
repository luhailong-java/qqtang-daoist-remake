# 城镇金瓦亭与道童守护像

金瓦亭 3056 与道童守护像 3060 根据项目的同编号原创美术重新构图。金瓦亭用密实的瓦面、门柱和台阶表现轮廓，道童守护像用抬起的法勺、束发和铜绿底座保持原生尺寸下的识别度。导出帧分别为 45×62 和 63×92，保留原有帧头和偏移。编码后两档透明覆盖最大差分别为 2.56% 和 9.23%，五张留存地图的字节与原摆放证据一致。 [原生预览](native-contact.png) · [帧窗与摆放](source-geometry.json) · [画稿生成记录](town-props-master.png.generation.json)

从仓库根目录执行 `python -B assets/maps/spring-native-town-pavilion-statue-v1/prepare.py --check` 可复验编码，附加 `--verify-source` 可核对固定源包，附加 `--verify-client-maps <目录>` 可核对实际客户端的地图。3056 的破坏态仍需单独联调，地图运行画面待实机验收。

两条站立资源均已装入指定客户端，安装后的封包索引及逐帧像素已读回。 [安装回执](installation-receipt.json)

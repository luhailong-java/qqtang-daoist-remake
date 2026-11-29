# 现成完整世界资源原生接入候选

17资源／168个完整原位置／83类独立源与自有RGBA。翼147两资源32位；披风148–152十资源120位；入场1658一资源6位；场景氧气瓶item26一资源7位；名片框12501–12503明确walk单帧资源各1位。名片walk单帧只证明完整存储资源，不声称循环或整套动画完成。

所有现存4倍完整world画面均从真实自有母图按记录操作重新构造，RGBA逐像素相等后才转原生。没有用inventory图片替代世界动作，没有新生图，没有复制或蒙皮原Alpha。历史翼/披风生产用源Alpha边界框坐标作注册参考，不复制Alpha平面；实际自己的透明形状由自有母图重建证明。此次转换仅整帧4倍到1倍等比缩小，不做再次fit或crop。

保留全部原DIMG非像素字节、尺寸、mode、顺序和signed raw offset，含翼的[-5,10]与同像素不同offset。只对原本精确同RGBA的状态/资源共享同一自有像素；原本不同的83类在原生量化后仍为83类。12503 walk原格式为严格无尾部的65537/mode8，沿用现codec，不扩大未知suffix支持。

现成名片及氧气瓶的visible-proportions-differ-more-than-10-percent警告保留在每资源清单；格式通过不清除此警告。方向语义、原时序/循环、挂点、遮挡、运行和用户视觉仍待验。人物256画布动作、变身静态方向稿、缺状态名片、商品静态icons和怪物单图均未强导。

source-contract.json保留原ZIP/pkg/idx、逐原native路径和hash、每帧source metadata、完整原画来源。本批独立证据遍历分别核file/sha256与source/sourceSha256，不将派生输出SHA误套给祖先source，未改冻结批工具。contacts是按literal raw offset显示的源/自有浅底/自有深底静态对照，兼容负偏移及超declaredCanvas范围，它们不是客户端挂点或原速验收。实际安装以统一包回执为准，本批未改客户端、统一包或Git。

用带Pillow的Python运行 `scripts/build-native-ready-world.py --check` 重放所有源、母图像素、原生编码和清单字节，check不写文件。整款美术与手游完成仍false。

# 绛霞花翼的原生装备动作

绛霞花翼（装备 ID 111）在站立和行走时分别读取 `fpack13_stand.img`、`fpack13_walk.img`。两条原生路径各有 24 个帧位，以原始顺序保存四个方向、十二个独立画面和三组侧向镜像。绯红漆瓣和金边绛花由项目原创库存图重新绘制，双翼保留中央四像素空隙。翼面随三相起伏轻微变光。 [原生帧序预览](native-contact.png) · [原生登记与帧窗口](source-geometry.json)

编码读回后，两个透明阈值的可见边界与原生样本完全一致，覆盖面积最大偏差为 2.83%。帧头、原始偏移和重复次序均通过校验。安装前仅静态读取固定源包和指定客户端。人物叠层和实际播放效果仍待实机验收。 [逐帧覆盖记录](render-evidence.json) · [安装清单](manifest.json)

母图由内置图像工具制作，绘图参考为项目的绛霞花翼库存图。工具未披露本次生成模型和质量。 [原画](crimson-flower-master.png) · [生成提示](crimson-flower-prompt.txt) · [生成记录](crimson-flower-master.png.generation.json)

在仓库根目录执行 `python -B assets/native-client-world/spring-native-crimson-flower-wings-v1/prepare.py --check` 可逐字节复验。加 `--verify-source` 可核对固定源包，再加 `--verify-client <目录>` 可核对实际客户端中的两条松散资源路径。

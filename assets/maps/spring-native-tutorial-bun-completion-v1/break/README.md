# 抢包山教程爆毁图元

四种砖块按现有画稿区分青玉平面、青玉叶片、金玉凹点和金玉翘片。每种绘制受击开裂、断成两片、碎片上扬和落散四帧，共 16 帧。原生包保留每条路径的帧数、色彩编码、帧窗口、带符号偏移和非像素字节。 [逐帧读回预览](native-break-review-2x.png) · [安装资源与尺寸](manifest.json)

生成调用使用项目 OpenAI API 第 1 槽位（`sk-proj-...crkA`），模型 `gpt-image-2.6-sunburst`，画质 `max`。四张实际输入是本项目原有的 [青玉平砖](../../bun/pieces/8001-green-block.png)、[青玉叶砖](../../bun/pieces/8002-green-block-leaf.png)、[金玉凹点砖](../../bun/pieces/8003-yellow-block.png) 和 [金玉翘片砖](../../bun/pieces/8004-yellow-block-peel.png)。 [绘制指令](break-atlas-prompt.txt) · [生成回执](break-atlas-v1.png.generation.json) · [透明母图](break-atlas-v1.png)

所有帧读回后均保留真实透明，16 帧的像素内容各异。亮度与碎片数量以原生读回预览为准。对局触发、特效叠放和实机播放验收待记录。

```powershell
python -B assets/maps/spring-native-tutorial-bun-completion-v1/break/prepare.py --check
```

命令加上 `--capture-source` 时，同时复验本地固定原包的非像素帧字节和轮廓统计。

四套爆毁图已装入指定原生客户端。完整图像清单读回和隔离回滚均通过。 [原生安装方式](bun-break-overlay-v1/manifest.json) · [实际安装回执](installation-receipt.json)

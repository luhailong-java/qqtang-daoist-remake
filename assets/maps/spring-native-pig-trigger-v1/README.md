# 左右猪栏 9007 和 9008 的原生触发动作

左右猪栏各有 12 帧。第一帧与已装入的待机原画逐像素一致。后侧小猪依次受惊、蹲伏、跃起、腾空摆腿和落下，前侧小猪和花槽沿用原创待机图。前栏和底座的下方 27 行在每个编号的全部动作帧中保持同一像素内容。两个图元各出现在 15 张地图文件中，合计涉及 17 张不同的地图文件。[原生帧 2× 拼图](native-contact.png) · [源包与地图](source-geometry.json)

原生容器保留全部 24 个独立帧位、顺序、尺寸和带符号偏移。A8 和 A32 的轮廓外框逐帧与源窗口一致，非透明像素面积最大相差 3.60% 和 4.19%。`prepare.py --check` 可逐字节复验输出，具备固定参考包时可加 `--verify-source` 复验源路径和统计。实际触发、速度与观感待在客户端验收。[逐帧读回数据](render-evidence.json)

小猪动作和空栏素材均以两张项目自有的猪栏待机原画作输入，使用 OpenAI API Key 槽位 1（`sk-proj-...crkA`）、`gpt-image-2.6-sunburst` 与 `max` 画质生成。组帧只使用项目原画和这两张透明母版。[动作母版](master.png) · [动作回执](master.png.generation.json) · [空栏母版](pen.png) · [空栏回执](pen.png.generation.json) · [9007 输入](../pig/animation-candidates/9007/frames-compatible-x4/frame-000.png) · [9008 输入](../pig/animation-candidates/9008/frames-compatible-x4/frame-000.png)

两条触发资源已装入指定原生客户端，24 个帧位均通过读回。隔离安装验证了重复装入与精确恢复。 [安装回执](installation-receipt.json)

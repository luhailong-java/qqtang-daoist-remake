# 原生教程沙漠地图原创补绘

教程一绑定 `desert11_8.map`。本包补齐剩余六个摆放图元及金砖、朱砖、红鼓的三个爆毁资源。共九个图像资源、十五帧。各图元保留实际客户端的画布、帧宽高、原生图层和带符号偏移。

金果和青玉果盆沿用项目原创设计，由图像 API 重绘为较竖长的轮廓。长条嵌饰下使用同一张地图已经接入的 1142 原创沙纹铺底，适配源资源全不透明的 200×80 窗口。其余图元从同名原创画稿重新定位和切片。 [原生帧预览](native-preview.png) · [逐帧边界和透明度](render-evidence.json)

爆毁资源按各自原生帧位画出开裂、分离、散落三个动作。金砖和朱砖后段将生成的独立碎片分开定位，保持砖块比例和原生帧窗口。经原生解码，Alpha 8 和 32 的外缘相对源数值最多相差 1 像素，可见面积最大相差 6.36%。完整画面均来自项目原创或本次生成的素材。

果盆和爆毁画稿均实际使用 OpenAI API 槽位 1（`sk-proj-...crkA`）、`gpt-image-2.6-sunburst`、`max`。实际参考为本项目原创的金果盆、青玉果盆、金砖、朱砖、红鼓，以及第一版原创爆毁图作为后段返修的补充参考。 [果盆回执](planter-master.png.generation.json) · [爆毁回执](destruction-master.png.generation.json) · [返修回执](destruction-reflow.png.generation.json) · [参考图及哈希](selection.json)

```powershell
python -B assets/maps/spring-native-tutorial-desert-completion-v1/prepare.py --check
python -B assets/maps/spring-native-tutorial-desert-completion-v1/prepare.py --check --verify-source
```

第二条命令同时复验本机固定参考包。逐帧原生解码、窗口和边界有离线证据。实际教程播放和用户画面验收待记录。

六个站立资源和三个爆毁资源已按最终画稿清单装入指定原生客户端。已逐帧读回 15 帧，隔离目录可重复安装并精确回滚。 [原生安装清单](desert-tutorial-release-overlay-v1/manifest.json) · [实际安装回执](installation-receipt.json)

# 商城幻影移动特效

69 款幻影用同编号的项目原创库存画稿，按原生窗的位置和亮度分别制作阶段。保留单向容器、RGB565/A32 或 BGRA8、空帧与确切复帧。灯火、花瓣、云纹和水流的造型、色泽及原画路径逐件可查。

[逐款原画与帧记录](render-evidence.json) · [原生尺寸预览](preview/01.png) · [装配清单](manifest.json) · [隔离安装和恢复](fixture-receipt.json)

原生层叠和播放间隔待实机确认。在仓库根目录使用含 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-catalog-afterimages-motion-v1/prepare.py --check --fixture
```

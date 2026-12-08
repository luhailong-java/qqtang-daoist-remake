# 四款开放座舱赛车的原生四向站走

四套车身沿用各自商城原创图的深海蓝、白玉绿、朱橙和金青配色。侧向绘制底盘、前后轮与独立尾翼，正背面分别绘制车鼻及排气，两侧为驾驶者留出座舱。六拍轮毂和车身高光保留原生复帧节拍。 [蓝车](2775/native-contact.png) · [绿车](2776/native-contact.png) · [橙车](2777/native-contact.png) · [金青车](2778/native-contact.png)

原生八条站走路径共 192 个帧位，保留原生位置、透明度格式和镜像。两档透明度下角色面部遮盖没有增加，座舱与衣身叠放面积达到原生窗口要求。隔离安装、重复安装和逐字节恢复通过，比赛内乘坐与播放节拍待实机验收。 [逐帧证据](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json) · [安装清单](open-wheel-cars-loose-transaction-v1/manifest.json)

```powershell
python -B assets/native-client-world/spring-native-open-wheel-cars-v1/prepare.py --check --fixture
```

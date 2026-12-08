# 绿蛙装甲车与双灯轨车的原生四向站走

绿蛙车沿用商城原创图的鼓眼、玉壳和米白下颌，双灯轨车以双联玉灯、金铜顶板和履带区分。两款均补绘车鼻、后盖和镜向车身，灯光与履带按各自原生拍位变化。 [绿蛙车](3988/native-contact.png) · [双灯轨车](4289/native-contact.png)

四条站立和行走资源共 96 个非空帧位，原生尺寸、偏移、画布、色彩格式、复帧和镜像均保留。对角色面部叠层与衣身挂点做两档透明度检查。原素材只用于读取格式、动画和挂点约束。隔离预检、安装、重装和逐字节恢复通过。对局内乘坐和播放待实机验收。 [逐帧证据](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json) · [安装清单](frog-and-twin-lantern-rovers-loose-v1/manifest.json)

```powershell
python -B assets/native-client-world/spring-native-frog-and-twin-lantern-rovers-v1/prepare.py --check --fixture
```

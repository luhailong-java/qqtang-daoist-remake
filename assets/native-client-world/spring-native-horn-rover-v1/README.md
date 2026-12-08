# 暗角灵甲车的原生四向站走

四向复绘采用商城原创造型的弯角、深翠装甲和铜轮。车鼻灯随拍位变化，后方换成散热格栅，车身实际挂点和履带保持六拍。 [角色合成](4290/native-contact.png)

两条站立和行走资源共 48 个非空帧位。侧向保留原生 82×88 帧尺寸与镜向，贴图清除距实体 53 像素的四个孤立顶角像素。两档透明度均通过面部叠层、衣身挂点检查及隔离安装、重复安装和逐字节恢复。对局内播放待实机验收。 [逐帧证据](render-evidence.json) · [隔离回执](overlay/fixture-receipt.json) · [安装清单](horn-rover-loose-v1/manifest.json)

```powershell
python -B assets/native-client-world/spring-native-horn-rover-v1/prepare.py --check --fixture
```

# 烈焰剑与幻魔法杖的原生四向站走

烈焰剑按挂向绘制赤金护手、薄刃和独立火舌，幻魔法杖使用铜枝、蔷薇晶石与随步发光的护环。各方向按原生挂点注册，保留镜像与原复帧。 [两角色四向合成](preview/01.png)

原生四条路径、96 个非空帧位。逐帧核对格式、偏移、两档透明度与面部遮盖。隔离预检、安装、重复应用和逐字节恢复通过，待实机换装和对局播放验收。 [逐帧证据](render-evidence.json) · [安装清单](manifest.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-flame-blade-and-illusion-staff-v1/prepare.py --check --fixture
```

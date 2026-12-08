# 光能剑的原生四向站走

光能剑采用青玉护手、淡银紫刃和单独绘制的流光。强光帧保留四周电弧，弱光帧只留剑脊和淡光。四向沿原生偏移定位，共享原生镜像及复帧。 [两角色四向合成](preview/01.png)

两条原生 BGRA 路径、48 个非空帧位通过轮廓、透明度、原生分槽和面部遮挡核对。隔离预检、安装、重复应用与逐字节恢复通过，实机换装和走动节拍待走查。 [逐帧证据](render-evidence.json) · [安装清单](manifest.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-violet-lantern-blade-v1/prepare.py --check --fixture
```

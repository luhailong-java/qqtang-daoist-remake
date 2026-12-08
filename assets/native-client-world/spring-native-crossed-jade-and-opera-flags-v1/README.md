# 日月乾坤刀与京剧旗杆的原生四向站走

日月乾坤刀重绘碧玉双弯刃、金扣和侧视薄脊。京剧旗杆采用朱金丝锦、墨绿珠扣和两侧独立旗幕，走动沿原对局拍位舒展。两款独立绘制侧向、前向和背向，西向沿用原生镜像关系。 [两角色四向合成](preview/01.png)

原生四条路径与 96 个非空帧位通过尺寸、偏移、透明度、复帧、轮廓和面部遮盖核对。隔离预检、安装、重复应用和逐字节恢复通过，实机换装及对局播放待验收。 [逐帧证据](render-evidence.json) · [安装清单](manifest.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-crossed-jade-and-opera-flags-v1/prepare.py --check --fixture
```

# 六件 nPack 背饰的四向站走

机械翼与心饰翼独立绘制折拢侧翼和两面展开结构。凤羽与丝带沿各帧的原生挂点转动，保留绕身时的留空。纸凤风筝的站立和行走是两套不同画窗，分别装配。所有母图由内置 ImageGen 生成，东向、北向、南向独立绘制，西向遵守原生镜像和复帧关系。

| 物品 | 实际上传原画 | 新母图和用途 | 提示与生成收据 | 原生逐帧预览 |
| --- | --- | --- | --- | --- |
| 1670 玉扣机关翼 | [原画](../../native-client-ui/npack-extra-v1/painted-cells/class-053.png) | [三向母图](1670/master.png)，玉扣、铰链、折翎 | [提示](1670/prompt.txt) · [收据](1670/master.png.generation.json) | [站立](1670/stand-contact.png) · [走动](1670/walk-contact.png) |
| 1999 粉翎心饰翼 | [原画](../../native-client-ui/npack-extra-v1/painted-cells/class-080.png) | [三向母图](1999/master.png)，折拢单翼和粉色双翼 | [提示](1999/prompt.txt) · [收据](1999/master.png.generation.json) | [站立](1999/stand-contact.png) · [走动](1999/walk-contact.png) |
| 4163 凤凰尾羽 | [原画](../../native-client-ui/npack-extra-v1/painted-cells/class-158.png) | [三向母图](4163/master.png)，羽链的绕合与展开 | [提示](4163/prompt.txt) · [收据](4163/master.png.generation.json) | [站立](4163/stand-contact.png) · [走动](4163/walk-contact.png) |
| 4293 天宫金绦 | [原画](../../native-client-ui/npack-extra-v1/painted-cells/class-162.png) | [三向母图](4293/master.png)，金色窄带和红扣 | [提示](4293/prompt.txt) · [收据](4293/master.png.generation.json) | [站立](4293/stand-contact.png) · [走动](4293/walk-contact.png) |
| 4436 赤鸾云绦 | [原画](../../native-client-ui/npack-extra-v1/painted-cells/class-172.png) · [透明背饰版式](4293/master.png) | [三向母图](4436/master.png)，留空的双卷与赤心扣 | [提示](4436/prompt.txt) · [收据](4436/master.png.generation.json) | [站立](4436/stand-contact.png) · [走动](4436/walk-contact.png) |
| 4703 纸凤风筝 | [原画](../../native-client-ui/npack-extra-v1/painted-cells/class-185.png) | [三向母图](4703/master.png)，纸扎翼、骨架和尾绦 | [提示](4703/prompt.txt) · [收据](4703/master.png.generation.json) | [站立](4703/stand-contact.png) · [走动](4703/walk-contact.png) |

12 条原生 nPack 资源、288 个非空帧位。原生画窗、偏移、像素编码和复帧关系按实际站走文件保留。关羽、赵云的 Alpha 32／128 面部遮挡没有增加。隔离预检、应用、逐字节读回、重复应用与还原均通过。实机佩戴和步态节拍待走查。[安装清单](manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](fixture-receipt.json)

从仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-catalog-npack-folded-backs-v1/prepare.py --check --fixture
```

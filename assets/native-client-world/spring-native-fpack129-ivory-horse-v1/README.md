# 玉辔白马四向动作

商城 3826 的东西侧身使用[同编号侧视原画](../../native-client-ui/fpack-extra-v1/painted-cells/class-085.png)。内置 ImageGen 实际传入该原画作为身份和风格参考，补成[正背透明双格画稿](ivory-horse-front-and-back-source.png)。左格用于正向，右格用于背向。沿原生蹄部位置分别摆放两条可见腿，保留玉鞍、金蹄、朱红铃带和原生站走位置。 [实际提交的提示词、参考图和输出 SHA](source-provenance.json)

站立和行走各 24 帧，保留原生画布、偏移、复帧、东西镜像及非像素数据。关羽、赵云两档面部遮盖面积均未增加。隔离试装、读回、重复应用与逐字节恢复通过。实机跟随和播放待整包验收。 [站立四向叠放](preview/stand.png) · [行走四向叠放](preview/walk.png) · [实际帧文件](manifest.json) · [原画及逐帧校验](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack129-ivory-horse-v1/prepare.py --check --fixture
```

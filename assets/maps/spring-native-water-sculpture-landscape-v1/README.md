# 水寨沙岸与雕塑草坪

水寨沙岸 5036 覆盖 `water16_8` 的上沿 15×2 格，沙岸图面来自对应原生图元的原创画稿。雕塑草坪 12022 在 `sculpture03_8` 的右下角覆盖 5×2 格，使用同编号原创草地与现有 12001 草纹相接。草坪的上沿和左沿共 278 个边界像素，经 RGB565 编码读回与实际相邻地砖一致，交点过渡取相邻颜色。 [原生尺寸预览](native-contact.png) · [签名占地记录](source-geometry.json)

执行 `python -B assets/maps/spring-native-water-sculpture-landscape-v1/prepare.py --check` 离线复验。附加 `--verify-source` 与 `--verify-client-maps <目录>` 可校验固定源包和实际客户端地图。

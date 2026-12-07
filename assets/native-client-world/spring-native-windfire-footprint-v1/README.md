# 风火灵轮原生脚印

道具 1008 的原生世界图像是 `object/footprint/footprint3_stand.img`。玉心火轮和金色火屑取自本项目原创库存图，四个方向使用各自的转角与拖尾。每方向六帧经历亮起、扩展、减弱和消散，最后两帧保留原来的重复关系。 [逐帧预览](native-contact.png) · [原创库存图](../../items/footprints/icons/1008-wind-fire-wheels.png)

保留 40 × 40 逻辑画布、24 个原生帧窗、带符号偏移和每档 Alpha 的覆盖量。隔离副本通过原位安装、重复安装和精确恢复，指定客户端已装配并完成逐帧解码读回。对局中的触发频率、叠放与播放节拍待实机验收。 [原生帧窗与 Alpha](source-geometry.json) · [隔离回执](windfire-footprint-loose-overlay-v1/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-windfire-footprint-v1/prepare.py --check
```

# 第四种翼饰锻造光效

`config/avatarforge.ini` 将 `wing4` 登记为第 14 项，方向值为 3。`QQTSection.dll` 按六色分别选择双翼、左翼及右翼的 18 份 `wing4` 配方。每条轨道从 0 到 1200 ms，帧间隔 100 ms。左、右配方共用单翼图元，左轨原有的 X 轴负缩放保持不变。 [原生绑定、时间轴和色值](art-evidence.json)

| 原生图元 | 配方中的实际用途 | 逐帧读回 |
| --- | --- | --- |
| [164](magic0164.img) | 双翼暖底，红色保留暖底，绿色按原生 `(0,128,255)` 乘色 | [00](frames/164/00.png) · [01](frames/164/01.png) · [02](frames/164/02.png) · [03](frames/164/03.png) · [04](frames/164/04.png) · [05](frames/164/05.png) · [06](frames/164/06.png) · [07](frames/164/07.png) · [08](frames/164/08.png) · [09](frames/164/09.png) · [10](frames/164/10.png) · [11](frames/164/11.png) |
| [165](magic0165.img) | 白、黑、蓝、紫四种配方的双翼中性羽光 | [00](frames/165/00.png) · [01](frames/165/01.png) · [02](frames/165/02.png) · [03](frames/165/03.png) · [04](frames/165/04.png) · [05](frames/165/05.png) · [06](frames/165/06.png) · [07](frames/165/07.png) · [08](frames/165/08.png) · [09](frames/165/09.png) · [10](frames/165/10.png) · [11](frames/165/11.png) |
| [174](magic0174.img) | 左右两侧的暖底单翼，绿色侧翼按原生 `(0,255,128)` 乘色 | [00](frames/174/00.png) · [01](frames/174/01.png) · [02](frames/174/02.png) · [03](frames/174/03.png) · [04](frames/174/04.png) · [05](frames/174/05.png) · [06](frames/174/06.png) · [07](frames/174/07.png) · [08](frames/174/08.png) · [09](frames/174/09.png) · [10](frames/174/10.png) · [11](frames/174/11.png) |
| [175](magic0175.img) | 左右两侧共用白、黑、蓝、紫四种配方的中性单翼羽光 | [00](frames/175/00.png) · [01](frames/175/01.png) · [02](frames/175/02.png) · [03](frames/175/03.png) · [04](frames/175/04.png) · [05](frames/175/05.png) · [06](frames/175/06.png) · [07](frames/175/07.png) · [08](frames/175/08.png) · [09](frames/175/09.png) · [10](frames/175/10.png) · [11](frames/175/11.png) |

画稿取自已装项目原创 `object/fpack/fpack18_stand.img` 的丹羽凤翼。双翼使用展翅、半合、收束三张，单翼使用同向的展翅、半合、收束三张。用同一羽束裁切后逐帧过渡，并叠加羽缘柔光。暖底按原生可见档位校准暖色，中性稿保留配方染色空间。每帧的裁窗、插值位置与文件哈希可逐图核对。 [双翼展](../../items/wing-adornments/world-147/sprites/04-candidate.png) · [双翼半合](../../items/wing-adornments/world-147/sprites/05-candidate.png) · [双翼收](../../items/wing-adornments/world-147/sprites/06-candidate.png) · [单翼展](../../items/wing-adornments/world-147/sprites/10-candidate.png) · [单翼半合](../../items/wing-adornments/world-147/sprites/09-candidate.png) · [单翼收](../../items/wing-adornments/world-147/sprites/08-candidate.png) · [源图与裁窗哈希](art-evidence.json)

48 个帧位通过隔离安装、读回、重复应用和精确恢复验证。原生帧头、像素尺寸、带符号挂点、A5 透明度直方图以及 A8、A32 两级边界和覆盖面积逐帧一致。三个透明档位的平均色与源层差值最多为 3.53 个 RGB 级。六色预览按照原轨道调色和镜像，客户端在角色装备上的实际叠层与播放仍待验收。 [六色左右预览](native-review.png) · [四条图元时间轴](timeline-preview.png) · [隔离安装回执](forge-wing4-fixture-v1/fixture-receipt.json)

执行 `python -B assets/native-client-effects/spring-native-forge-wing4-plumes-v1/prepare.py --fixture --check` 可复验。

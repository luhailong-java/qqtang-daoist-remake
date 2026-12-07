# 云碟仙驾原生佩戴动作

商品 1320「云碟仙驾」的佩戴层用同款库存原画的奶白壳、青玉边、金色灯组和玉珠来识别。画面在角色腿部沿原窗口六拍起伏，灯组随拍变化。透明座舱开口露出人物，保留较低的玉珠扣。原资源用一个 `ear` 层叠在人物上，站立与行走共用现有图像序列和画布。本批使用同一层与原有偏移。 [登记、绘制顺序和原始位置](source-geometry.json)

| 原生帧位 | 图像 |
| --- | --- |
| 00–05 侧向悬浮六拍 | [00](native-00.png) · [01](native-01.png) · [02](native-02.png) · [03](native-03.png) · [04](native-04.png) · [05](native-05.png) |
| 06–11 居中悬浮六拍 | [06](native-06.png) · [07](native-07.png) · [08](native-08.png) · [09](native-09.png) · [10](native-10.png) · [11](native-11.png) |
| 12–17 原生侧向镜像六拍 | [12](native-12.png) · [13](native-13.png) · [14](native-14.png) · [15](native-15.png) · [16](native-16.png) · [17](native-17.png) |
| 18–23 原生居中复用六拍 | [18](native-18.png) · [19](native-19.png) · [20](native-20.png) · [21](native-21.png) · [22](native-22.png) · [23](native-23.png) |

- [原画](master-v1.png) 包含侧向和居中两种开放座舱。切片后按各组原尺寸缩放，灯组沿六拍呈现强弱，右左镜像和位置沿用原资源关系。[生成回执](master-v1.png.generation.json) 索引实际传入的同款原画与项目风格图。内置工具未披露实际模型和质量。
- [24 位原生比例对照](native-contact.png) 同时显示单层和人物叠放，源窗口为 38 × 19 或 38 × 21。两档透明度的包围框与原位一致，覆盖偏差至多 9.52%。[逐图记录](render-evidence.json)
- [原生容器](ear6.img) 同时绑定 `object/ear/ear6_stand.img` 与 `object/ear/ear6_walk.img`。隔离夹具安装后两次各读回 48 个非空位，重复安装幂等，原样恢复两条松散文件。实机内的时序和遮挡继续待验。 [接入清单](saucer-motion-overlay-v1/manifest.json) · [夹具回执](saucer-motion-overlay-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-cloud-saucer-v1/prepare.py --check --verify-source
python -B assets/native-client-world/spring-native-cloud-saucer-v1/verify-fixture.py
```

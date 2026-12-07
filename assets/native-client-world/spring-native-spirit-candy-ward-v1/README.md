# 灵糖护罩的原生佩戴动作

装备 300「灵糖护罩」的青玉糖膜本体与暖金云纹延用已交付的同款库存绘画。斜向反光从右沿出现、掠过内侧、从左沿退去，最后回到静止透光的薄膜。护罩内部是透明的，角色由客户端另行绘制，头部、衣服和靴子在效果叠放时保持可见。

固定客户端装备目录将商品 300 注册为 `ear3`。客户端读取 `object/ear/ear` 路径前缀，`player_z.ini` 的站立与行走四向绘制层级一致。目标 `object/ear/ear3_stand.img` 和 `object/ear/ear3_walk.img` 共用同一原始字节流。新图保留原生 100 × 100 画布、逐帧偏移、48–52 × 61–66 像素窗口及全部镜像和复用关系。24 个位置各自保留原槽，四组每组六相，第三、第四组各自与第二组同像素。原动画时长仍由客户端控制。 [注册、源几何和透明度](source-geometry.json)

| 原生帧位 | 六相画面 |
| --- | --- |
| 00–05 首组 | [右沿起光](native-00.png) · [右侧移入](native-01.png) · [扫过中部](native-02.png) · [左侧退出](native-03.png) · [左沿余光](native-04.png) · [透光轮廓](native-05.png) |
| 06–11 原镜像组六相 | [06](native-06.png) · [07](native-07.png) · [08](native-08.png) · [09](native-09.png) · [10](native-10.png) · [11](native-11.png) |
| 12–17 同源复用六相 | [12](native-12.png) · [13](native-13.png) · [14](native-14.png) · [15](native-15.png) · [16](native-16.png) · [17](native-17.png) |
| 18–23 同源复用六相 | [18](native-18.png) · [19](native-19.png) · [20](native-20.png) · [21](native-21.png) · [22](native-22.png) · [23](native-23.png) |

- [母图](master-v1.png) 保存六相原创绘画。[生成回执](master-v1.png.generation.json) 逐项记录实际传入的同款原画、透明气泡及如意纹参考、提示和工具输出。内置工具未披露实际模型与画质。
- [原生位置和叠放预览](native-contact.png) 展示空护罩与穿戴叠放。导出时清掉源画外围残留的低透明度底色。原来的两档透明包围框保持逐像素一致，面积偏差最高 11.24%。[逐帧透明和取图坐标](render-evidence.json)
- [接入清单](ward-motion-overlay-v1/manifest.json) 为两条原生路径绑定 [同一画面容器](ear3.img)。隔离夹具覆盖两次各 48 帧静态解码读回，重复安装保持相同字节，还原恢复两个原文件。客户端内的穿戴观感及实际播放速度待验证。 [夹具回执](ward-motion-overlay-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-spirit-candy-ward-v1/prepare.py --check --verify-source
python -B assets/native-client-world/spring-native-spirit-candy-ward-v1/verify-fixture.py
```

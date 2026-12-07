# 玉风飞车的原生佩戴动作

商品 1478「玉风飞车」使用玉绿轮罩、象牙白车壳和细金云纹。侧面可辨两轮，正面是一对琥珀灯，背面是一对朱红尾灯。车体保持原装备层的低位和朝向。这里交付佩戴美术和明暗变化，车辆玩法仍由现有客户端定义。 [商品登记、图层与逐帧几何](source-geometry.json)

| 视向 | 原生六个位置（A、B 交替） |
| --- | --- |
| 东向 | [00](native-00.png) · [01](native-01.png) · [02](native-02.png) · [03](native-03.png) · [04](native-04.png) · [05](native-05.png) |
| 北向车尾 | [06](native-06.png) · [07](native-07.png) · [08](native-08.png) · [09](native-09.png) · [10](native-10.png) · [11](native-11.png) |
| 西向原生侧面镜像 | [12](native-12.png) · [13](native-13.png) · [14](native-14.png) · [15](native-15.png) · [16](native-16.png) · [17](native-17.png) |
| 南向车头 | [18](native-18.png) · [19](native-19.png) · [20](native-20.png) · [21](native-21.png) · [22](native-22.png) · [23](native-23.png) |

- [三视向原画](master-v1.png) 包含独立的右侧面、车尾和车头。切片保留原窗口和偏移；每组保留车灯颜色以及可辨的 A/B 明暗，西面沿用原镜像关系。[生成回执](master-v1.png.generation.json) 记录实际传入的同款原画和项目风格图。内置工具未披露实际型号和质量。
- [原生比例佩戴及单层预览](native-contact.png) 并排展示原槽位内的车身和人物叠放。两档透明度的包围框与原位一致，面积偏差最高 4.06%。[逐帧位置、来源与透明度](render-evidence.json)
- [原生容器](ear9.img) 同时用于 `object/ear/ear9_stand.img` 和 `object/ear/ear9_walk.img`。两态共 48 个非空位置，保存四组 `A/B/A/B/A/B` 排列及共计 8 种独立画面。固定资源未声明逐帧毫秒数，实际播放仍由客户端处理。 [接入清单](roadster-motion-overlay-v1/manifest.json)
- 隔离夹具两次均独立读回 48 个位置，重复安装维持相同字节，随后还原两个松散文件。实际换装画面和播放待客户端验收。 [夹具回执](roadster-motion-overlay-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-jade-wind-roadster-v1/prepare.py --check --verify-source
python -B assets/native-client-world/spring-native-jade-wind-roadster-v1/verify-fixture.py
```

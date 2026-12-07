# 翼饰锻造 wing2 · 丹羽火翼光效

锻造第二款翼饰补齐正面和两侧的六色显示。四条包内 `magic*.img` 各有 12 帧，合计 48 帧。沿用 `avatarforge.ini` 的 `form.12=wing2`，以及 `QQTSection.dll` 的正面、左向、右向路径格式。每个 `.eff` 的图像编号、色乘数、X 镜像、100 ms 间隔与 1,200 ms 末键均从归档读回。四条目标没有找到额外的 `.eff` 消费者。

[正面与左右六色浅深底对照](native-review.png) · [原生帧序预览](timeline-preview.png) · [逐帧与 18 条实际绑定](art-evidence.json)

红、绿正面读取 0160，红、绿两侧读取 0170。白、黑、蓝、紫正面读取 0161，两侧读取 0171。左向由原生描述镜像右向图。绿色正面色乘数为 `(0, 128, 255)`，两侧为 `(0, 255, 128)`，所以正面偏蓝、两侧偏绿。黑色沿用原有零 RGB 色乘数，浅底上可见原有透明层次。

## 逐图用途

### 160 正面红、绿

暖焰双翼和中央留空。

[0 ms](frames/160/00.png) · [100 ms](frames/160/01.png) · [200 ms](frames/160/02.png) · [300 ms](frames/160/03.png) · [400 ms](frames/160/04.png) · [500 ms](frames/160/05.png) · [600 ms](frames/160/06.png) · [700 ms](frames/160/07.png) · [800 ms](frames/160/08.png) · [900 ms](frames/160/09.png) · [1000 ms](frames/160/10.png) · [1100 ms](frames/160/11.png)

### 161 正面白、黑、蓝、紫

淡焰双翼基色，供六色配置中的四路染色。

[0 ms](frames/161/00.png) · [100 ms](frames/161/01.png) · [200 ms](frames/161/02.png) · [300 ms](frames/161/03.png) · [400 ms](frames/161/04.png) · [500 ms](frames/161/05.png) · [600 ms](frames/161/06.png) · [700 ms](frames/161/07.png) · [800 ms](frames/161/08.png) · [900 ms](frames/161/09.png) · [1000 ms](frames/161/10.png) · [1100 ms](frames/161/11.png)

### 170 侧向红、绿

侧向暖焰，对应两条镜像描述。

[0 ms](frames/170/00.png) · [100 ms](frames/170/01.png) · [200 ms](frames/170/02.png) · [300 ms](frames/170/03.png) · [400 ms](frames/170/04.png) · [500 ms](frames/170/05.png) · [600 ms](frames/170/06.png) · [700 ms](frames/170/07.png) · [800 ms](frames/170/08.png) · [900 ms](frames/170/09.png) · [1000 ms](frames/170/10.png) · [1100 ms](frames/170/11.png)

### 171 侧向白、黑、蓝、紫

侧向淡焰基色，对应两条镜像描述。

[0 ms](frames/171/00.png) · [100 ms](frames/171/01.png) · [200 ms](frames/171/02.png) · [300 ms](frames/171/03.png) · [400 ms](frames/171/04.png) · [500 ms](frames/171/05.png) · [600 ms](frames/171/06.png) · [700 ms](frames/171/07.png) · [800 ms](frames/171/08.png) · [900 ms](frames/171/09.png) · [1000 ms](frames/171/10.png) · [1100 ms](frames/171/11.png)

## 项目自有画稿

- 丹羽翼片来自已接入的 `fpack18_stand.img` 的三个对应原创源姿势，用于收翎、平扫、展开。 [收翎](../../items/wing-adornments/world-147/sprites/08-candidate.png) · [平扫](../../items/wing-adornments/world-147/sprites/09-candidate.png) · [展开](../../items/wing-adornments/world-147/sprites/10-candidate.png) · [丹羽原始生成记录](../../items/wing-adornments/world-147/phoenix-v1.png.generation.json)
- 焰尾取自已接入的 `flame4_stand.img` 的三个原创阶段，用于成形、散开和余烬。 [成形](../flames-own-v1/decoded/flame4_stand/004.png) · [散开](../flames-own-v1/decoded/flame4_stand/005.png) · [余烬](../flames-own-v1/decoded/flame4_stand/006.png) · [火焰来源清单](../flames-own-v1/manifest.json)

这批为项目现有原创画面的裁切、重组、调色和原生编码。源透明度只取固定资源的直方图和两档边界统计，像素位置由原创画面决定。读回保留初始帧窗、带符号偏移、容器非像素数据、透明度直方图和 A8/A32 边界。 [安装夹具回执](forge-wing2-fixture-v1/fixture-receipt.json)

独立夹具通过预检、安装、读回、重复安装和恢复。玩家实机佩戴与播放观感待验。

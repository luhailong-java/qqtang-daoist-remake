# 爆竹流光罩

爆竹流光罩是编号 `1007` 的已登记环身挂件。铜金护环镶有朱红爆竹，点亮后火星掠过外缘并逐渐熄灭。正面爆闪沿下半圈经过，留出脸部可见区。

## 原生接入

- [正式 IMG](ear4.img) 同时用于 `object/ear/ear4_stand.img` 和 `object/ear/ear4_walk.img`。固定发行档登记两条散件路径，原始 IMG 字节完全一致。图标 `res/uiRes/icon/ear/ear4.img` 已有自己的原创图，本批提供场内环身图层。
- 站立和行走各四个视角、每向六帧。保留 `100×100` 声明画布、24 个实际像素窗口和各自的原生偏移、RGB565/A5、DIMG 非像素区、17 组图像共享关系与六组水平镜像。站立和行走层级均保留上 `85`、下 `95`、左和右 `90`。 [登记与逐帧校验](art-evidence.json)
- [原生小图连板](native-contact.png) 按原始视角槽、六个相位与每帧原生偏移显示。 [角色可读性连板](native-actor-readability.png) 以项目玉掌竹熊作原大双层合成，所有视角均将护罩画在身躯上方，供检查脸部遮挡。两张连板为静态合成。
- [离线安装清单](firecracker-surround-fixture-v1/manifest.json) 和 [隔离回执](firecracker-surround-fixture-v1/fixture.json) 覆盖两条散件的试装、回读、重跑和逐字节恢复。场内穿戴与播放留待实机目验。

## 生成原画

- [环绕原画](orbit-master.png) 提供护环、爆竹与六个点亮相位。制作时收紧原画浅雾状透明边，保住中心与导出格之间的透明区。 [实传提示词](orbit-prompt.txt) · [生成回执](orbit-generation.json)
- [正面原画](frontal-master.png) 提供朝向镜头的橙红爆闪。成片使用同一套铜金护环，将正面原画的暖色火舌叠入相应相位。 [实传提示词](frontal-prompt.txt) · [生成回执](frontal-generation.json)
- 两次原画生成实际传入三张项目原创图。 [爆竹流光罩图标](../../items/surroundings/icons/1007-firecracker-aura.png) 定义朱红爆竹与金黄身份。 [玉光护环](../../effects/spring-jade-shield-activation-v1/04-held.png) 对照半透明护环。 [云火余焰](../../effects/spring-cloudfire-burst-v1/03-disperse.png) 对照朱红火舌与暖金余烬。

## 逐帧文件

每格为 IMG 回读的透明 PNG，保留各自原生像素窗口。列序为该视角的循环播放顺序。

| 原生视角槽 | 点亮 | 火星偏移 | 短焰峰值 | 余焰 | 暗化 | 返回起点 |
| --- | --- | --- | --- | --- | --- | --- |
| 第一槽 | [00](frames/frame-00.png) | [01](frames/frame-01.png) | [02](frames/frame-02.png) | [03](frames/frame-03.png) | [04](frames/frame-04.png) | [05](frames/frame-05.png) |
| 第二槽 | [06](frames/frame-06.png) | [07](frames/frame-07.png) | [08](frames/frame-08.png) | [09](frames/frame-09.png) | [10](frames/frame-10.png) | [11](frames/frame-11.png) |
| 第三槽 | [12](frames/frame-12.png) | [13](frames/frame-13.png) | [14](frames/frame-14.png) | [15](frames/frame-15.png) | [16](frames/frame-16.png) | [17](frames/frame-17.png) |
| 第四槽 | [18](frames/frame-18.png) | [19](frames/frame-19.png) | [20](frames/frame-20.png) | [21](frames/frame-21.png) | [22](frames/frame-22.png) | [23](frames/frame-23.png) |

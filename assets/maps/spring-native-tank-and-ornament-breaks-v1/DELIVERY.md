# 坦克物件与日轮摆件破坏动画

六件地图物件补齐 18 张可见破坏帧，保留三个原生终止空位。已核对 18 张实际地图和 718 处正向摆位。 [原生解码总览](native-contact.png)

| 图元 | 游戏画面与实际文件 |
| --- | --- |
| 19038 金色沙袋 | [原地接续](19038/die-00.png) · [沙袋撕开](19038/die-01.png) · [金棕碎布散开](19038/die-02.png) |
| 19043 开口木箱 | [站姿接续](19043/die-00.png) · [木箱缺角](19043/die-01.png) · [木片与角钉散开](19043/die-02.png) |
| 19033 金绶道具箱 | [站姿接续](19033/die-00.png) · [系带与箱板开裂](19033/die-01.png) · [两件道具弹起](19033/die-02.png) |
| 16102 青玉点纹台 | [点纹面初裂](16102/die-00.png) · [台角松开](16102/die-01.png) · [青玉块分离](16102/die-02.png) |
| 3054 铜日轮台 | [站姿接续](3054/die-00.png) · [日轮面开裂](3054/die-01.png) · [铜角掉落](3054/die-02.png) |
| 3055 朱日轮台 | [站姿接续](3055/die-00.png) · [朱色日轮面开裂](3055/die-01.png) · [金边错位](3055/die-02.png) |

[坦克物件母版](tank-master.png)实际附入[原生站姿](tank-props-break-owned-contact.png)。[摆件母版](ornament-master.png)实际附入[原生石台站姿](ornament-props-break-owned-contact.png)。两次都使用[已验收的破坏帧](../spring-native-relief-exploration-breaks-v1/native-contact.png)作同风格参考。[坦克碎片修订](tank-cutout-master.png)还实际附入首张坦克母版，最后用于沙袋和开口木箱的末帧。 [坦克生成回执](tank-master.png.generation.json) · [摆件生成回执](ornament-master.png.generation.json) · [碎片生成回执](tank-cutout-master.png.generation.json)

坦克地图以固定客户端的目录与动作表核对编号 19 的 `tank` 路径及动作 6 的 `die` 路径，再用原生属性表和地图层字节验证三件物件的尺寸、位置和生命期。五件物件的破坏首帧接续项目原创站姿，沙袋原画沿原生窗口上移一像素。沙袋与开口木箱的碎片末帧保留原生低透明度边缘的占用范围。各可见帧在 A8 与 A32 的轮廓边界误差不超过一像素，覆盖面积误差不超过 12%。 [逐帧透明覆盖、原生定位及地图证据](art-evidence.json)

`python -B assets/maps/spring-native-tank-and-ornament-breaks-v1/prepare.py --check --fixture` 可重放编码、隔离安装和恢复。加 `--verify-client-maps <目录>` 可比对客户端映射程序、道具属性和实际地图文件。 [原包基线夹具回执](tank-ornament-fixture-v1/fixture-receipt.json)

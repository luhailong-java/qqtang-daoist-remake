# 青岩钺童四向行走

变身 55 在 `Player55.ini` 的行走动作读取 `object/body/body15501_walk.img`，与已经安装的四向站姿同属青岩钺童。保留原生右、背、左、正面的方向顺序。每向第 3、6 帧继续共用和站立逐字节同源的过步画面，两组迈步位置使用分别绘制的相反落脚。侧面核对每只手的木柄与各自一片玉钺刃。

| 方向 | 原生帧回读 |
| --- | --- |
| 右 | [00](frames/walk-00.png) · [01](frames/walk-01.png) · [02](frames/walk-02.png) · [03](frames/walk-03.png) · [04](frames/walk-04.png) · [05](frames/walk-05.png) |
| 背 | [06](frames/walk-06.png) · [07](frames/walk-07.png) · [08](frames/walk-08.png) · [09](frames/walk-09.png) · [10](frames/walk-10.png) · [11](frames/walk-11.png) |
| 左 | [12](frames/walk-12.png) · [13](frames/walk-13.png) · [14](frames/walk-14.png) · [15](frames/walk-15.png) · [16](frames/walk-16.png) · [17](frames/walk-17.png) |
| 正面 | [18](frames/walk-18.png) · [19](frames/walk-19.png) · [20](frames/walk-20.png) · [21](frames/walk-21.png) · [22](frames/walk-22.png) · [23](frames/walk-23.png) |

16 个新画姿态和已装站姿的四个共用画面组成 24 个原生位置。相机、双斧与青玉云纹沿用同身份画稿。每次生成或编辑均实际附入已确认角色母图和修正版四向站姿。 [青岩钺童原画](../../../characters/motion-generated/transformations/avatar-55-jade-stone-axe-child/master.png) · [已接入的四向站姿原画](../../../characters/motion-generated/transformations/avatar-55-jade-stone-axe-child/idle-four-directions-v2.png)

| 母画 | 用途 | 来源 |
| --- | --- | --- |
| [jade-walk-right-master.png](jade-walk-right-master.png) | 右向近脚先落地和承重 | [实际附件和回执](jade-walk-right-master.png.generation.json) |
| [jade-right-axes-master.png](jade-right-axes-master.png) | 右向远脚先落地和承重，补全近手短钺 | [实际附件和回执](jade-right-axes-master.png.generation.json) |
| [jade-walk-up-master.png](jade-walk-up-master.png) | 背向左右换脚 | [实际附件和回执](jade-walk-up-master.png.generation.json) |
| [jade-walk-left-master.png](jade-walk-left-master.png) | 左向近脚先落地和承重 | [实际附件和回执](jade-walk-left-master.png.generation.json) |
| [jade-left-reverse-master.png](jade-left-reverse-master.png) | 左向远脚先触地 | [实际附件和回执](jade-left-reverse-master.png.generation.json) |
| [jade-left-weight-master.png](jade-left-weight-master.png) | 左向远脚承重，近脚在后抬起 | [实际附件和回执](jade-left-weight-master.png.generation.json) |
| [jade-walk-down-master.png](jade-walk-down-master.png) | 正面双脚交替 | [实际附件和回执](jade-walk-down-master.png.generation.json) |
| [jade-right-reverse-master.png](jade-right-reverse-master.png) | 右向补钺编辑前的步态附件 | [实际附件和回执](jade-right-reverse-master.png.generation.json) |

逐帧保留 100 × 100 声明画布内的原生尺寸、有符号挂点、脚底世界坐标、原位置顺序及重复关系。深、浅底检查保持双手斧柄、相反落脚和走向。临时变身后的实际走动与站走切换仍待客户端目验。 [深浅底原生序列](native-review.png) · [实际路径与逐帧证据](art-evidence.json) · [原版隔离安装](axe-child-walk-fixture-v1/fixture-receipt.json) · [客户端包副本安装](axe-child-walk-live-v1/fixture-receipt.json)

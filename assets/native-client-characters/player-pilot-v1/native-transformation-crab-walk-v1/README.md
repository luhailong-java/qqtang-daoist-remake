# 碧甲灵蟹原生双步

`object/body/body15401_walk.img` 的原生声明为单方向两帧。原生读取 `Player54.ini`。本批保留正面抬钳、双眼、翡翠云甲和同一侧红结，绘制两张反向交替步态。

| 原生帧 | 脚步 |
| --- | --- |
| [0 左外两足与右内足承重](walk-00.png) | 左内靴弯起，右内靴落地。两条右外腿抬起。 |
| [1 右外两足与左内足承重](walk-01.png) | 右内靴弯起，左内靴落地。两条左外腿抬起。 |

[原生尺寸前后步与六趾对照](native-contact.png)的上排为 1× 原生图，下排标出 4× 读回位置，蓝点为该相承重腿，玫红点为抬腿。原生缩小后，六个趾尖在两帧的纵向投影分别变化 1、5、2、2、3、4 像素，内靴各抬起 2 像素。两帧足底落在与[既有站姿](../native-transformation-standing-v1/54/stand-00.png)同一条 Y=78 基线上。

第一稿已具外腿反相，两只内靴仍同时落地。第二稿沿用外腿动作并将内靴改为交替抬起。两次实际传入[抬钳站姿母图](../native-transformation-standing-v1/crab-standing-master.png)和[原有同身份画稿](../../../characters/motion-generated/transformations/avatar-54-jade-shell-crab/master.png)，第二次另外传入第一稿作为修图输入。 [首稿及记录](crab-walk-tripods-v1-master.png.generation.json) · [采用母稿](crab-walk-tripods-v2-master.png) · [选用版本记录](crab-walk-tripods-v2-master.png.generation.json)

容器保留 49×60 与 46×57 两个原始窗口、偏移和非像素字节。第一帧将可见主体限定到 Y=78 对应的区域，原生窗底保留两行透明间隙，用于两帧相同着地高度。相对对齐后的参照主体，透明边界差最多 1 像素，覆盖量差最多 11.85%。 [原生序列与支撑度量](art-evidence.json) · [安装夹具回执](crab-walk-fixture-v1/fixture-receipt.json)

隔离夹具通过预检、安装、逐帧读回、重复安装和还原。播放节奏和变身接续仍待实机验证。

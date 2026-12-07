# 玉掌竹熊四向原生行走

`object/body/body14401_walk.img` 保留四个原生方向、每向六个位置，共 24 位置、21 个不同画面。顺序是右向、背向、左向、正面。步态延续已绑定的[玉掌竹熊原生站姿](../native-transformation-standing-second-v1/README.md)，保留耳叶、玉绿云纹护腕和腹前饰件。

| 朝向 | 六帧原生读回 |
| --- | --- |
| 右向 | [1](frames/walk-00.png) · [2](frames/walk-01.png) · [3](frames/walk-02.png) · [4](frames/walk-03.png) · [5](frames/walk-04.png) · [6](frames/walk-05.png) |
| 背向 | [1](frames/walk-06.png) · [2](frames/walk-07.png) · [3](frames/walk-08.png) · [4](frames/walk-09.png) · [5](frames/walk-10.png) · [6](frames/walk-11.png) |
| 左向 | [1](frames/walk-12.png) · [2](frames/walk-13.png) · [3](frames/walk-14.png) · [4](frames/walk-15.png) · [5](frames/walk-16.png) · [6](frames/walk-17.png) |
| 正面 | [1](frames/walk-18.png) · [2](frames/walk-19.png) · [3](frames/walk-20.png) · [4](frames/walk-21.png) · [5](frames/walk-22.png) · [6](frames/walk-23.png) |

右向、背向、左向的两个经过姿势分别沿用原生重复对 0/3、6/9、12/15。正面的第二个经过姿势保留单次眨眼。四向均检查相反的脚步及对应摆臂，正背面的相反支撑另外核对了原生解码后的鞋底高度。 [原生动作并排预览](native-contact.png) · [逐帧与步相证据](art-evidence.json)

| 方向母稿 | 实际传入的站姿 | 生成记录 |
| --- | --- | --- |
| [右向](right-walk-master.png) | [右向站姿](../native-transformation-standing-second-v1/44/stand-00.png) | [右向生成记录](right-walk-master.png.generation.json) |
| [背向](back-walk-master.png) | [背向站姿](../native-transformation-standing-second-v1/44/stand-01.png) | [背向生成记录](back-walk-master.png.generation.json) |
| [左向](left-walk-master.png) | [左向站姿](../native-transformation-standing-second-v1/44/stand-02.png) | [左向生成记录](left-walk-master.png.generation.json) |
| [正面](front-walk-master.png) | [正面站姿](../native-transformation-standing-second-v1/44/stand-03.png) | [正面生成记录](front-walk-master.png.generation.json) |

四张母稿另实传了[身份原画](../../../characters/motion-generated/transformations/avatar-44-jade-palm-bamboo-bear/master.png)和[历史四向稿](../../../characters/motion-generated/transformations/avatar-44-jade-palm-bamboo-bear/idle-four-directions-v1.png)。右向第二帧修正了额外的背侧前掌，只使用[实际修图](right-walk-repair-master.png)中对应一格，裁取时清除了低透明度的外围雾边。 [局部修图参考与生成记录](right-walk-repair-master.png.generation.json) · [四向来源格序与修图裁口](pose-selection.json)

原生头、逐帧尺寸和偏移保留。各方向的最低承重脚底和站姿处于同一基线，右、左为 Y=83，背、正为 Y=82。独立夹具通过预检、安装、读回、重复安装和还原。移动切换与播放时序仍待实机验证。 [安装夹具回执](panda-walk-fixture-v1/fixture-receipt.json)

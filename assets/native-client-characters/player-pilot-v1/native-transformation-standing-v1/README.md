# 三件临时变身的原生站姿

碧甲灵蟹、青羽云鸭和青岩钺童各有独立的原生身体资源。本批导出并读回 3 条 `stand.img`、共 9 帧。三种形态的行走帧仍待完成。

| 形态 | 原生站姿读回 | 画面用途 |
| --- | --- | --- |
| 54 碧甲灵蟹 | [0 正面](54/stand-00.png) | 全身正面，双钳举起，翡翠云甲、红结和太极扣沿用原有身份。只绑定原生唯一的站姿。 |
| 41 青羽云鸭 | [0 向右](41/stand-00.png) · [1 背面](41/stand-01.png) · [2 向左](41/stand-02.png) · [3 正面](41/stand-03.png) | 切换身体视向时使用独立原画。保留双侧云帽、浅绒和玉纹短披。 |
| 55 青岩钺童 | [0 向右](55/stand-00.png) · [1 背面](55/stand-01.png) · [2 向左](55/stand-02.png) · [3 正面](55/stand-03.png) | 侧向和背面保留小斧及握柄关系。正背面登记优先保持脸、胸和腰的比例，外侧斧宽随原生帧窗调整。 |

## 原画和记录

| 形态 | 原画 | 依据 |
| --- | --- | --- |
| 54 | [举钳站姿母稿](crab-standing-master.png) | 实际传入[原有碧甲身份](../../../characters/motion-generated/transformations/avatar-54-jade-shell-crab/master.png)和[项目道童画法](../../../characters/runtime/daoist-child.png)。[逐图生成记录](crab-standing-master.png.generation.json)保存输入、提示词和结果哈希。实际型号与画质由宿主管理，工具未披露。 |
| 41 | [青羽云鸭四向原画](../../../characters/motion-generated/transformations/avatar-41-qingyu-cloud-duck/idle-four-directions-v1.png) | 采用原有四格透明图。 [生成记录](../../../characters/motion-generated/transformations/avatar-41-qingyu-cloud-duck/idle-four-directions-v1.png.generation.json) |
| 55 | [青岩钺童四向修正版](../../../characters/motion-generated/transformations/avatar-55-jade-stone-axe-child/idle-four-directions-v2.png) | 采用侧面斧刃修复后的原有四格透明图。 [生成记录](../../../characters/motion-generated/transformations/avatar-55-jade-stone-axe-child/idle-four-directions-v2.png.generation.json) |

将 41 和 55 的四个固定源站姿槽逐帧解码后，两组可见次序均为向右、背面、向左、正面。据此将对应自有画稿排入原生索引。固定客户端的三份 Player INI 分别绑定 Body15401、Body14101、Body15501。碧甲灵蟹在 48 × 57 帧窗内使用 `[26,21]` 挂点，其余方向各沿用原生偏移和脚底坐标。 [原始 INI 与索引记录](../../../characters/motion-generated/transformations/native-body-direction-evidence.json)

[原生挂点预览](native-contact.png) · [逐帧透明与挂点证据](art-evidence.json) · [安装夹具回执](temporary-standing-fixture-v1/fixture-receipt.json)

完整读回保留 100 × 100 声明画布、逐帧原尺寸、方向数、挂点和非像素字节。导出脚底坐标与源帧一致，A8/A32 透明边界最大差 1 像素，覆盖像素量最大差 11.96%。独立安装夹具通过预检、安装、读回、再装和还原。进入战斗的变身触发及叠层表现待原生实机验收。

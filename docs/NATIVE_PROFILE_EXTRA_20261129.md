# 道家Q版名片/平台/聊天背景库存准备：2026-11-29

当前bundle4267为排除基线；源194路径排除已装31后，namecard145、platform8、chatBg10，共163非空单帧/163独立完整RGBA，无别名，无尾。139个mode3、24个mode8。
按用途分8页：五页名片各24、第六页名片25、平台8、聊天背景10；所有格都有原生目标，不设unused空格。各自原画布/裁片大小/偏移/版本/mode/非pixel字节完整保留。
实际打开源页：[1, 2, 3, 4, 5, 6, 7, 8]；准备请求8/8。
卡片/场景自身实心内景不强制挖空；物件和完整卡片外侧真透明。不能用统一纸底代替底座、器物或镂空区域的真实Alpha0。不复用旧Alpha或套同图改色。
未声称原时序、世界场景/挂点、客户端运行、整款或手游完成。旧8张特定已验收帧不推广为本批类别验收。

实际原生导出163、独立RGBA163；本批实际返回（含真修稿）8张。原始WARN 373条保留；A>=8裁切0，A1..7重采样尾部超原生边界27503，原母图/完整原格全部保留。

实际成功返回与工具提交分开记：成功返回8条，已知失败提交1条，已知工具提交至少9；失败返回0图、模型侧生成数null不猜测，原失败记录保留。

所有163原生目标、实际母图、完整ownership格/unused/修稿（如有）及全部拼图原图的实际参考绝对路径与用途：`assets/native-client-ui/profile-extra-v1/reference-inputs.json`。本批调用计数只计当前母图/真实修稿，历史已验收玉环相关生成证据另列，不重计成新生成。

6枚platform9021–9026指环逐格检查真正Alpha0封闭内孔，主孔须占可见包络至少2%，tiny透明散点不能冒充中空；raw/native及独立回读都检查，不能用源Alpha蒙皮。

实际native浅/深底1x/2x接触表见manifest.previews；逐页打开记录`native-contact-review-20261129.json`，独立回读`native-independent-readback-20261129.json`，只读回放收据`readonly-replay-receipt-20261129.json`都在本批目录。source单独回读/参考审计是静态证据，不代表用户视觉或运行通过。

## assets/native-client-ui/profile-extra-v1/mother-profile-01-v1.png

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-mail.png` — 当前用户邮件：玉绿/象牙白/暖金/朱砂的层次和金玉木绢质感，不复制UI/人物/文字；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-team.png` — 当前用户组队：圆润Q版人物与物件、细描边和小图明暗，不复制头像/控件；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-tooltip-paper.png` — 仅明确纸卡/绢牌/券的纸纤维、细金边；不得给环、钥匙、玩具组加纸底；原图 `F:\work\image\designs\equipment-ui-20261009\tooltip-paper-source.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-world-map.png` — 仅指定海浪/建筑/庭园/木石草水/环境色的Q版画法，不复制地图布局或把所有格画成山水；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-contact-01.png` — 本页实际源形状/方向/组件/数量与内景主题；拼图所含全部原图列在sourceReferenceCompositeMembers

参考拼图全部原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-000.png` — namecard1
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-001.png` — namecard2
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-002.png` — namecard3
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-003.png` — namecard4
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-004.png` — namecard6
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-005.png` — namecard7
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-006.png` — namecard8
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-007.png` — namecard9
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-008.png` — namecard10
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-009.png` — namecard11
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-010.png` — namecard12
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-011.png` — namecard14
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-012.png` — namecard15
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-013.png` — namecard16
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-014.png` — namecard17
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-015.png` — namecard18
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-016.png` — namecard19
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-017.png` — namecard20
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-018.png` — namecard22
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-019.png` — namecard23
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-020.png` — namecard24
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-021.png` — namecard25
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-022.png` — namecard26
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-023.png` — namecard27

## assets/native-client-ui/profile-extra-v1/mother-profile-02-v1.png

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-mail.png` — 当前用户邮件：玉绿/象牙白/暖金/朱砂的层次和金玉木绢质感，不复制UI/人物/文字；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-team.png` — 当前用户组队：圆润Q版人物与物件、细描边和小图明暗，不复制头像/控件；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-tooltip-paper.png` — 仅明确纸卡/绢牌/券的纸纤维、细金边；不得给环、钥匙、玩具组加纸底；原图 `F:\work\image\designs\equipment-ui-20261009\tooltip-paper-source.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-world-map.png` — 仅指定海浪/建筑/庭园/木石草水/环境色的Q版画法，不复制地图布局或把所有格画成山水；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-contact-02.png` — 本页实际源形状/方向/组件/数量与内景主题；拼图所含全部原图列在sourceReferenceCompositeMembers

参考拼图全部原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-024.png` — namecard28
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-025.png` — namecard29
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-026.png` — namecard30
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-027.png` — namecard31
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-028.png` — namecard32
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-029.png` — namecard33
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-030.png` — namecard34
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-031.png` — namecard35
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-032.png` — namecard36
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-033.png` — namecard37
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-034.png` — namecard38
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-035.png` — namecard39
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-036.png` — namecard40
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-037.png` — namecard41
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-038.png` — namecard42
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-039.png` — namecard43
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-040.png` — namecard44
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-041.png` — namecard45
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-042.png` — namecard46
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-043.png` — namecard47
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-044.png` — namecard48
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-045.png` — namecard49
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-046.png` — namecard50
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-047.png` — namecard51

## assets/native-client-ui/profile-extra-v1/mother-profile-03-v1.png

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-mail.png` — 当前用户邮件：玉绿/象牙白/暖金/朱砂的层次和金玉木绢质感，不复制UI/人物/文字；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-team.png` — 当前用户组队：圆润Q版人物与物件、细描边和小图明暗，不复制头像/控件；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-tooltip-paper.png` — 仅明确纸卡/绢牌/券的纸纤维、细金边；不得给环、钥匙、玩具组加纸底；原图 `F:\work\image\designs\equipment-ui-20261009\tooltip-paper-source.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-world-map.png` — 仅指定海浪/建筑/庭园/木石草水/环境色的Q版画法，不复制地图布局或把所有格画成山水；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-contact-03.png` — 本页实际源形状/方向/组件/数量与内景主题；拼图所含全部原图列在sourceReferenceCompositeMembers

参考拼图全部原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-048.png` — namecard52
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-049.png` — namecard53
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-050.png` — namecard54
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-051.png` — namecard55
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-052.png` — namecard56
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-053.png` — namecard57
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-054.png` — namecard58
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-055.png` — namecard59
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-056.png` — namecard60
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-057.png` — namecard61
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-058.png` — namecard62
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-059.png` — namecard63
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-060.png` — namecard64
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-061.png` — namecard65
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-062.png` — namecard66
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-063.png` — namecard67
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-064.png` — namecard68
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-065.png` — namecard69
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-066.png` — namecard70
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-067.png` — namecard71
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-068.png` — namecard72
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-069.png` — namecard73
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-070.png` — namecard74
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-071.png` — namecard75

## assets/native-client-ui/profile-extra-v1/mother-profile-04-v1.png

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-mail.png` — 当前用户邮件：玉绿/象牙白/暖金/朱砂的层次和金玉木绢质感，不复制UI/人物/文字；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-team.png` — 当前用户组队：圆润Q版人物与物件、细描边和小图明暗，不复制头像/控件；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-tooltip-paper.png` — 仅明确纸卡/绢牌/券的纸纤维、细金边；不得给环、钥匙、玩具组加纸底；原图 `F:\work\image\designs\equipment-ui-20261009\tooltip-paper-source.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-world-map.png` — 仅指定海浪/建筑/庭园/木石草水/环境色的Q版画法，不复制地图布局或把所有格画成山水；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-contact-04.png` — 本页实际源形状/方向/组件/数量与内景主题；拼图所含全部原图列在sourceReferenceCompositeMembers

参考拼图全部原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-072.png` — namecard76
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-073.png` — namecard77
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-074.png` — namecard78
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-075.png` — namecard79
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-076.png` — namecard80
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-077.png` — namecard81
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-078.png` — namecard90
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-079.png` — namecard91
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-080.png` — namecard92
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-081.png` — namecard93
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-082.png` — namecard94
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-083.png` — namecard95
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-084.png` — namecard96
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-085.png` — namecard97
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-086.png` — namecard98
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-087.png` — namecard100
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-088.png` — namecard101
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-089.png` — namecard102
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-090.png` — namecard103
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-091.png` — namecard105
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-092.png` — namecard106
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-093.png` — namecard107
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-094.png` — namecard110
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-095.png` — namecard111

## assets/native-client-ui/profile-extra-v1/mother-profile-05-v1.png

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-mail.png` — 当前用户邮件：玉绿/象牙白/暖金/朱砂的层次和金玉木绢质感，不复制UI/人物/文字；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-team.png` — 当前用户组队：圆润Q版人物与物件、细描边和小图明暗，不复制头像/控件；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-tooltip-paper.png` — 仅明确纸卡/绢牌/券的纸纤维、细金边；不得给环、钥匙、玩具组加纸底；原图 `F:\work\image\designs\equipment-ui-20261009\tooltip-paper-source.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-world-map.png` — 仅指定海浪/建筑/庭园/木石草水/环境色的Q版画法，不复制地图布局或把所有格画成山水；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-contact-05.png` — 本页实际源形状/方向/组件/数量与内景主题；拼图所含全部原图列在sourceReferenceCompositeMembers

参考拼图全部原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-096.png` — namecard113
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-097.png` — namecard114
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-098.png` — namecard115
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-099.png` — namecard116
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-100.png` — namecard117
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-101.png` — namecard118
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-102.png` — namecard119
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-103.png` — namecard121
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-104.png` — namecard122
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-105.png` — namecard123
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-106.png` — namecard124
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-107.png` — namecard125
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-108.png` — namecard126
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-109.png` — namecard127
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-110.png` — namecard128
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-111.png` — namecard129
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-112.png` — namecard130
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-113.png` — namecard131
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-114.png` — namecard132
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-115.png` — namecard133
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-116.png` — namecard134
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-117.png` — namecard135
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-118.png` — namecard136
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-119.png` — namecard137

## assets/native-client-ui/profile-extra-v1/mother-profile-06-v1.png

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-mail.png` — 当前用户邮件：玉绿/象牙白/暖金/朱砂的层次和金玉木绢质感，不复制UI/人物/文字；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-team.png` — 当前用户组队：圆润Q版人物与物件、细描边和小图明暗，不复制头像/控件；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-tooltip-paper.png` — 仅明确纸卡/绢牌/券的纸纤维、细金边；不得给环、钥匙、玩具组加纸底；原图 `F:\work\image\designs\equipment-ui-20261009\tooltip-paper-source.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-world-map.png` — 仅指定海浪/建筑/庭园/木石草水/环境色的Q版画法，不复制地图布局或把所有格画成山水；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-contact-06.png` — 本页实际源形状/方向/组件/数量与内景主题；拼图所含全部原图列在sourceReferenceCompositeMembers

参考拼图全部原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-120.png` — namecard138
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-121.png` — namecard139
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-122.png` — namecard140
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-123.png` — namecard141
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-124.png` — namecard142
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-125.png` — namecard143
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-126.png` — namecard144
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-127.png` — namecard145
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-128.png` — namecard146
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-129.png` — namecard147
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-130.png` — namecard148
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-131.png` — namecard149
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-132.png` — namecard150
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-133.png` — namecard151
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-134.png` — namecard152
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-135.png` — namecard153
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-136.png` — namecard154
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-137.png` — namecard155
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-138.png` — namecard156
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-139.png` — namecard157
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-140.png` — namecard158
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-141.png` — namecard159
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-142.png` — namecard160
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-143.png` — namecard161
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-144.png` — namecard162

## assets/native-client-ui/profile-extra-v1/mother-profile-07-v1.png

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-mail.png` — 当前用户邮件：玉绿/象牙白/暖金/朱砂的层次和金玉木绢质感，不复制UI/人物/文字；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-team.png` — 当前用户组队：圆润Q版人物与物件、细描边和小图明暗，不复制头像/控件；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-tooltip-paper.png` — 仅明确纸卡/绢牌/券的纸纤维、细金边；不得给环、钥匙、玩具组加纸底；原图 `F:\work\image\designs\equipment-ui-20261009\tooltip-paper-source.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\accepted-jade-ring-138-phase13.png` — 已由用户验收的138相位13静态PNG：仅玉质/金边/真实中空/闪光画法；不代表本批指环身份、几何、挂点、时序或类别验收；原图 `E:\work\qqtang-daoist-remake\assets\items\head-adornments\world\138\frame-013-138-envelope-fix-v1.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-contact-07.png` — 本页实际源形状/方向/组件/数量与内景主题；拼图所含全部原图列在sourceReferenceCompositeMembers

参考拼图全部原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-145.png` — platform10
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-146.png` — platform14
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-147.png` — platform9021
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-148.png` — platform9022
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-149.png` — platform9023
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-150.png` — platform9024
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-151.png` — platform9025
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-152.png` — platform9026

## assets/native-client-ui/profile-extra-v1/mother-profile-08-v1.png

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-mail.png` — 当前用户邮件：玉绿/象牙白/暖金/朱砂的层次和金玉木绢质感，不复制UI/人物/文字；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-team.png` — 当前用户组队：圆润Q版人物与物件、细描边和小图明暗，不复制头像/控件；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-tooltip-paper.png` — 仅明确纸卡/绢牌/券的纸纤维、细金边；不得给环、钥匙、玩具组加纸底；原图 `F:\work\image\designs\equipment-ui-20261009\tooltip-paper-source.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\style-reference-world-map.png` — 仅指定海浪/建筑/庭园/木石草水/环境色的Q版画法，不复制地图布局或把所有格画成山水；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-contact-08.png` — 本页实际源形状/方向/组件/数量与内景主题；拼图所含全部原图列在sourceReferenceCompositeMembers

参考拼图全部原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-153.png` — chat0
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-154.png` — chat1
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-155.png` — chat2
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-156.png` — chat3
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-157.png` — chat4
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-158.png` — chat5
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-159.png` — chat6
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-160.png` — chat7
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-161.png` — chat8
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\profile-extra-v1\source-decoded\class-162.png` — chat9


# 经典人物改版：剩余UI旧英雄依赖审计

2026-11-30，只读核对基础837条UI路径、192项绘图输入（171个唯一文件）和24份自有renderer来源，对照当前4604条统一选中清单。所有记录输入SHA吻合，捕获期间字节、尺寸及mtime稳定；没有读写实际客户端下载目录，没有GUI、原程序执行或生图。精确SHA、各路径与实际打开的35张图见[机器报告](CLASSICS_REMAINING_UI_DEPENDENCIES_20261130.json)。

当前92条角色UI已由经典人物批次按精确SHA替换。旧生成器仍保留20个旧身份的PAINT_INPUTS作为历史，但它们对应的92条选中目标已换新；不能把历史代码仍有旧路径等同于活动资源回流。基础837路径中745条仍采用原自有SHA。

这份有限依赖图中，仍选中的直接旧playable人物复用只有已定位的18条：13张宣传图、2张默认资料GIF，以及任务界面的3条。前15条由promo-boy/daoist-child与promo-girl/lotus-healer进入确定性布局；后3条直接引用旧daoist-child-256/moon-shadow-256头像。两组都已交独立制作批次处理，此报告只冻结当前仍旧的选中SHA，不提前记作替换完成。

| 原生路径 | renderer | 明确旧人物输入 |
|---|---|---|
| ui/pawnshop/pawnshopad.img | promo-treasure | daoist-child.png |
| ui/selSect/ad2_0113_xinnian.img | promo-newyear | daoist-child.png |
| ui/selSect/ad2_0216_qingren.img | promo-bond | lotus-healer.png |
| ui/selSect/ad2_0310_zhishu.img | promo-wood | daoist-child.png |
| ui/selSect/ad2_0817_jianh.img | promo-sword | daoist-child.png |
| ui/selSect/ad2_0826_huanlegu.img | promo-adventure | lotus-healer.png |
| ui/selSect/ad2_0831_aizxl.tga | promo-stars | lotus-healer.png |
| ui/selSect/ad2_0831_bianf.img | promo-moonwalk | lotus-healer.png |
| ui/selSect/ad2_0831_kaixue.img | promo-initiation | daoist-child.png |
| ui/selSect/ad2_1110_boss.img | promo-mountains | daoist-child.png |
| ui/selSect/ad2_1216_sdj.img | promo-lanterns | lotus-healer.png |
| ui/selSect/ad_0910_girl.img | promo-lotus | lotus-healer.png |
| ui/selSect/ad_1007_icetea.img | promo-tea | daoist-child.png |
| res/uiRes/avt_boy.gif | promo-profile-boy | daoist-child.png |
| res/uiRes/avt_girl.gif | promo-profile-girl | lotus-healer.png |
| object/ui/task/btn_free.img | storage-practice | moon-shadow-256.png |
| object/ui/task/btn_greenHand.img | storage-practice | daoist-child-256.png |
| object/ui/task/dlg_taskSelect.img | storage-task-select | daoist-child-256.png、moon-shadow-256.png |

实际打开登录800×600图、六张其他大底图，以及共享world-v2原图：均为空场景、店铺陈设、面板或字标，未见可辨旧playable英雄烘焙。world-v2 SHA为`df713082592761fab54e0ff29c55094dda780064857b9a5bdc3bb5b8fee2c41f`；不能因文件名含qqtang就推定应重画。另实际查看两张仪式空场景，没有烘焙玩家人物。

17个extra图标的15个数字后缀来自PVEBossInfo.m_iImageID，xxm/zjl的13模块常量树绑定仍未建立；它们的独立制作记录明确没有复用旧sourceRole头像或变身母版。17个当前55px图标均实际打开。数值后缀、看起来像人或与某类长者相似，都不足以证明是某个旧playable英雄；不据此盲换成文学RoleID。两张仪式NPC母版（红衣女司仪、白须月结老者）也已实际打开，分别进入6条仪式画像/确认框。它们是单独NPC范围，未声称已变为三国/水浒/西游人物。

浏览器主入口index.html的四张静态图为关羽、林冲、孙悟空、赵云；当前源码对idle/trapped做经典身份过滤，对run限制为当前本地ID/经典slug。art.html仍是历史候选画廊，rig-preview.html明示为旧道童实验页；它们不是主游戏角色来源。此处只做静态路径审计，未重跑此前91项检查，也不保证以后任意新清单或所有动态加载分支。

本审计没有在该837路径/绘图输入闭环中发现第19条明确旧playable母版复用；这一结论不覆盖全部11972源图片、世界动作、所有库存/名片变体或运行页面。18条实际替换与其他独立NPC范围、整款美术、全部UI运行终验仍应分开记录，fullUiComplete/fullGameArtComplete均为false。

## 本次实际查看图像（只读）

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\ui__selSect__bg_login-00.png` — Selected native large screen/background at native pixel dimensions；SHA256 `b04765fc68089a4d883c31c36cdcc4e2c44c5851e28e6ebe297a14ea3dbd76e0`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__bg__bg_selSect-00.png` — Selected native large screen/background at native pixel dimensions；SHA256 `7a846e6ca0de37c21a8a5a239c7e0bd52ccf7b908f394fc9f4fdb08d996b1c84`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__bg__bg_selRoom-00.png` — Selected native large screen/background at native pixel dimensions；SHA256 `26fea47aa6b359503a4e3850c78c3973eca8e726dedce0ea2ec31174b49f55e4`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__bg__bg_room-00.png` — Selected native large screen/background at native pixel dimensions；SHA256 `3bab345b64f7266ccd7ddeccdf09838227e359fbf5fd62db41a7955a446175ed`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__bg__bg_shop-00.png` — Selected native large screen/background at native pixel dimensions；SHA256 `0f69e909aad9596b50f1e400a4977ca079b710f6613bbf01b65fef2dfcdbc443`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__bg__bg_logo-00.png` — Selected native large screen/background at native pixel dimensions；SHA256 `664e792c31fc278dc5c1f471d34f195c0e59977ac3a9a3e8957bc126c9d14cc9`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__deal__bg_pawnshop-00.png` — Selected native large screen/background at native pixel dimensions；SHA256 `965cd0d2412e9bd2ea7c15863793a79a23f7a31c2efcef09f07b1cf92d2dc7c1`。
- `E:\work\qqtang-daoist-remake\assets\qqtang-world-v2.png` — Shared own scene used by login/major chrome；SHA256 `df713082592761fab54e0ff29c55094dda780064857b9a5bdc3bb5b8fee2c41f`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__task__btn_free-00.png` — Confirm selected old playable portrait use；SHA256 `f858f28c3f60dbeabe56e7c59f76ba9576a8698a4f0e68768dc3a98fd7d6456a`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__task__btn_greenHand-00.png` — Confirm selected old playable portrait use；SHA256 `f534b138093b73df494dc6394586d41edbcaee4c9beceaa622e3c8d8dd3ff5ea`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__task__dlg_taskSelect-00.png` — Confirm selected old playable portrait use；SHA256 `c14c26bbfbc7eb61ca4e5a391ec5a2c27eb161a313b2c15736ec3705f5b3a1a3`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\res__uiRes__avt_boy.gif-00.png` — Example/default-profile direct legacy hero dependency；SHA256 `d8e07cedf3d3f55b3026ab290c4eddd6ff238330d6031a2b61659af0027459ac`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\res__uiRes__avt_girl.gif-00.png` — Example/default-profile direct legacy hero dependency；SHA256 `be4b18c1396ef68a921848f36ce8ec0f671fc9df6dab6d3ad6b565cc61782cd4`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\ui__selSect__ad2_0113_xinnian-00.png` — Example/default-profile direct legacy hero dependency；SHA256 `8dd9fbf205a0eb265bb734567d228ec9be62f2ca2cf2127c2e8af4f2cd41114b`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\social-marriage-reference\illustrations\cinnabar-ceremony-officer-master.png` — Separate ceremony NPC/scene scope；SHA256 `01bcabd1f2e46c881c281585b346c68b240d583cc46edd0ebd31a7d0cc3990aa`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\social-marriage-reference\illustrations\moon-knot-sage-master.png` — Separate ceremony NPC/scene scope；SHA256 `32fea0d87ca26fd497e6447ca10604ce6f5bd9723e14a75c29a51e455486bdcc`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\social-marriage-reference\illustrations\red-covenant-court-master.png` — Separate ceremony NPC/scene scope；SHA256 `c20198fd2f60dffddbdd415bccf0e939f747e77ffb9d6ee0aab062b655cae427`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\social-marriage-reference\illustrations\moon-peach-garden-master.png` — Separate ceremony NPC/scene scope；SHA256 `3e6fc8e6af6e86d6c475863530129335324a3107799245fdc21af63f5a074c30`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_67-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `3c9a10012f9d97c1fa27668eab5d40acf4775a5fa378e8bc7e93d444c4da18ec`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_69-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `14966b000714fafa5b1d69e488cac2dcc0d40a6a8a6f9de684bc32b3b17e4312`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_72-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `9953764acea6dbe6367736dacb63158881aacfdbc64c4d25d880c4b2b1e0a3aa`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_73-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `6e1f701ad4a0b035101d675a59aca47d9459d9615a7727f4f6e446a6e1e7e32d`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_75-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `623dda3d08ef8d29526304f20fc8a8d6b8cfe0da642e3135d18daf60c0b14051`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_77-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `d6d2766c1f4d68d0972d15bdc905d6f9e2182be704e0a033acada933d0813b6c`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_78-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `9b08eb39b509caeed6d926add75f76a8140c3f312f608bd9c91ea3857db17594`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_79-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `ee4cefe257352bfffbd804ca82d3c8e616f539a08bf6b241a4965ba32a3ca779`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_81-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `e4a354334b8253e112cf88cefd61982a1b5acf65554a151d98cc59bc3bd854a2`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_85-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `8bc524b5093715f22c15529d1a432f07720de325e50aef91aac211ce7b0e26ec`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_117-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `8862221e341567d0d218d391924bf9b97debb55a0be86c9043902812711df028`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_118-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `82ce8735767b2d97fed54111f0eb3b686108f2490bfd49e0fd416a1f1efd773a`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_119-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `54f19e51c77143c22a80522f340da5ceeded874449dfe6512521b8b47b5c0c9b`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_124-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `431aa1a868a3eb47f30cc2115d7c0814b6c3c4fb57be848dd387d706190a9604`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_125-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `bae2b736cf9dbbbb583ed4de7fadff7493e942aa53421d6f42a3018ee1b54dd9`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_xxm-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `80219281de5f6a39bc5cbb0e07496c62fc2ee9033a6d9df2c0799e89372bdfc2`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\login-v1\decoded\object__ui__room__char__icon_zjl-00.png` — Extra PVE/unbound UI icon at native size；SHA256 `34e77d1f8acc4789858bda577021ab6a329253c9fdc8f32892b42541309d43f1`。

本次没有生成或编辑图片，也没有制作参考拼图；上述全为已存在图像的只读查看。没有《三国志11》游戏图输入；本审计本身不作任意视觉相似性的版权判断。

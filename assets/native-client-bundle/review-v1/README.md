# 统一原生图片安装包

春节升级包括「云灯驿」登录背景、区域选择纸绢窗框与深玉名单底、「结伴灯廊」房间、「迎春衣阁」商城和朱砂通用关闭按钮。此前玉绢版的登录面板、三个按钮、频道与选房底图共 6 条继续采用。 [登录图](../../../docs/NATIVE_SPRING_FESTIVAL_ENTRY.md) · [区域选择](../../../docs/NATIVE_SPRING_FESTIVAL_SERVER_PICKER_20261130.md) · [房间与商城](../../../docs/NATIVE_SPRING_FESTIVAL_ROOM_SHOP_20261130.md) · [关闭按钮](../../../docs/NATIVE_SPRING_FESTIVAL_DIALOG_CLOSE_20261130.md) · [当前安装回执](../../../docs/native-client-installation-20261130-spring-dialog.json)

当前实际目录已安装 **4,604 个自有图形资源／6,965 个非空帧位**。清单列出6,968帧记录，源结构声明6,969。110 条人物相关 UI 共128帧，其中角色92条、宣传和默认资料15条、任务3条，均已换成经典道家Q版。在这批人物图、6条玉绢与5条春节专项升级之外，基础UI清单还直接提供716条。 [当前清单](manifest.json) · [源合同](source-contract.json) · [人物替换记录及参考](../../../docs/CLASSICS_UI_LEGACY_RESOLUTION_20261130.md) · [20位母版](../../../docs/CLASSICS_CHARACTER_DELIVERY_20261129.md)

1,109 条索引指向自有像素流，另 2,373 条沿用原索引。打包和松散图像共涉及 3,497 个实际文件。最后一次升级替换一条已占用的打包图，四帧尺寸与偏移照原资源，原包前缀通过检查。Client.exe 未改，原程序未执行。 [隔离安装、重复安装、双回读及逐字节恢复](../../../docs/native-ui-install-fixture-20261130-spring-dialog.json)

静态清查的1,005条非库存UI图像路径及3,205条库存图像路径已覆盖，不能据此证明所有动态页面、启动媒体、PE内嵌图标及运行效果已完成。人物连续动作、佩戴世界状态、地图全态、怪物／特效和音频继续制作。**全部UI运行终验、整款美术和手游交付仍未完成。** [逐源路径覆盖与剩余](../../../docs/native-art-coverage-20261129.md) · [背景逐成图参考](../../../docs/NATIVE_BG_EXTRA_READBACK_20261129.md) · [QQ堂参照源](../../../docs/QQTANG_REFERENCE_SOURCE.md)

## 以下为11月15日历史批次

当时统一包为 **1,568资源／2,634非空位置**：UI865／1618、库存583／602、五件头饰世界10／240、地图110／174。以下数字保留对应日期范围，不是当前安装量。[历史回读](../../../docs/native-client-installation-20261115B.json)

原object.pkg完整前缀保留，882条索引指向自有zlib流，其他2,600条不变；替换686个松散图像，总688个实际文件。原文件备份保留在忽略的 `.artifacts/native-client-ui-backup/review-v1/` 客户端专属子目录。Client.exe不变。副本已通过安装、重复安装、两次完整解码回读和688文件恢复；真实客户端未运行。

11月15日首批增加58件PVE地图和105足球／111玫瑰／120信封三个聊天符号，沿用现有原创画稿，没有新模型调用。地图总候选190件／294位，默认110件／174位；旧68件Alpha问题和新12件砖块误分石地问题继续排除。65件PVE候选的区域分类、原Alpha分辨率轮廓及接缝警告仍保留，其中53件在安装子集中，尚未视觉验收。[PVE说明](../../native-client-maps/pve-v1/README.md) · [表情预览](../../native-client-ui/emotion-symbols-v1/contact-native-light-dark.png)

第二批再新增25件独立绘制的单帧符号，实际调用内置imagegen一次，1254×1254RGBA母图及提示词、提交／返回元数据、每件处理链均保留。实际模型与质量未披露，记录为null。使用明确归属边界切分，Alpha≥8裁切0像素，低Alpha1–7外围裁切60像素；原母图及完整切片保留。[25件与透明沟槽说明](../../../docs/NATIVE_EMOTION_STATIC_20261115.md) · [原生小尺寸预览](../../native-client-ui/emotion-static-v1/contact-native-light-dark.png)

头饰和地图保留完整注册四倍帧整体降采样；库存与静态符号按完整自有可见主体等比适配。3941库存版本／尾部兼容例外继续待运行。TGA保留原头尾与方向，GIF保留原时间属性及C4控制位，调色板／LZW长度可变。[格式](../../../docs/NATIVE_UI_FORMATS_20261114.md)

使用带Pillow的Python校验或恢复（将命令中的python替换为本机已配置的解释器）：

```powershell
python -B scripts/build-native-pve-art.py --check
python -B scripts/build-native-emotion-symbols.py --check
python -B scripts/build-native-emotion-static.py --check
python -B scripts/merge-native-map-batches.py --check
python -B scripts/build-native-art-bundle.py --check
python -B scripts/install-native-ui.py --client-root "$env:USERPROFILE\Downloads\ABDM\Compressed\QQTang-Local\QQTang-Local\runtime\client-patched"
python -B scripts/install-native-ui.py --client-root "$env:USERPROFILE\Downloads\ABDM\Compressed\QQTang-Local\QQTang-Local\runtime\client-patched" --restore
```

共享链接颜色和五份UI文案数据独立于图形包，图片恢复不撤回数据层。撤回数据时先文字、再颜色；颜色工具不会直接覆盖132ffe组合版本。[文字及恢复](../../native-client-ui/brand-text-v1/README.md) · [颜色及恢复](../../native-client-ui/text-color-v1/README.md)

当时尚余140个聊天表情／564个位置和2622个库存图像路径；这些是11月15日差额，当前表情已纳入。当前缺口以本文开头的新覆盖账为准。[历史差额](../../../docs/NATIVE_UI_REMAINING_20261115B.md) · [历史交付](../../../docs/ART_DELIVERY_20261115B.md)

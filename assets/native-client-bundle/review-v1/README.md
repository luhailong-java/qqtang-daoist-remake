# 统一原生图片安装包

2026-11-15。当前统一包 **1,543资源／2,609非空位置**：UI840／1593、库存583／602、五件头饰世界10／240、地图110／174。UI另保留1个结构空位。用户提供的目录已升级并完整静态回读。[清单](manifest.json) · [源合同](source-contract.json) · [实际回读](../../../docs/native-client-installation-20261115.json)

原object.pkg完整前缀保留，882条索引指向自有zlib流，其他2,600条不变；替换661个松散图像，总663个实际文件。原文件备份保留在忽略的 `.artifacts/native-client-ui-backup/review-v1/` 客户端专属子目录。Client.exe不变。副本已通过安装、重复安装、两次完整解码回读和663文件恢复；真实客户端未运行。

本批增加58件PVE地图和105足球／111玫瑰／120信封三个聊天符号，均沿用现有原创画稿，没有新模型调用。地图总候选190件／294位，默认110件／174位；旧68件Alpha问题和新12件砖块误分石地问题继续排除。65件PVE候选的区域分类、原Alpha分辨率轮廓及接缝警告仍保留，其中53件在安装子集中，尚未视觉验收。[PVE说明](../../native-client-maps/pve-v1/README.md) · [表情预览](../../native-client-ui/emotion-symbols-v1/contact-native-light-dark.png)

头饰和地图保留完整注册四倍帧整体降采样；库存与静态符号按完整自有可见主体等比适配。3941库存版本／尾部兼容例外继续待运行。TGA保留原头尾与方向，GIF保留原时间属性及C4控制位，调色板／LZW长度可变。[格式](../../../docs/NATIVE_UI_FORMATS_20261114.md)

使用带Pillow的Python校验或恢复（将命令中的python替换为本机已配置的解释器）：

```powershell
python -B scripts/build-native-pve-art.py --check
python -B scripts/build-native-emotion-symbols.py --check
python -B scripts/merge-native-map-batches.py --check
python -B scripts/build-native-art-bundle.py --check
python -B scripts/install-native-ui.py --client-root "$env:USERPROFILE\Downloads\ABDM\Compressed\QQTang-Local\QQTang-Local\runtime\client-patched"
python -B scripts/install-native-ui.py --client-root "$env:USERPROFILE\Downloads\ABDM\Compressed\QQTang-Local\QQTang-Local\runtime\client-patched" --restore
```

共享链接颜色和五份UI文案数据独立于图形包，图片恢复不撤回数据层。撤回数据时先文字、再颜色；颜色工具不会直接覆盖132ffe组合版本。[文字及恢复](../../native-client-ui/brand-text-v1/README.md) · [颜色及恢复](../../native-client-ui/text-color-v1/README.md)

**全部UI和整款美术仍未完成。** 165个聊天表情／589个位置和2622个库存图像路径待换；人物完整动作、其余装扮、地图全态、怪物、特效、音频和运行验收继续待补。[最新差额](../../../docs/NATIVE_UI_REMAINING_20261115.md) · [本次完整交付](../../../docs/ART_DELIVERY_20261115.md)

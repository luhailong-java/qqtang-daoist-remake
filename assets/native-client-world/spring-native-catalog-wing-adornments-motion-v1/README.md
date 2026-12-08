# 商城翅饰原生站立和行走

本批依据 16 件装备各自的原创库存画稿制作四向佩戴动作。通过原生轮廓、固定图层、原位和逐帧面部遮挡检查后导出，保留原文件的方向、编码、镜像和复帧关系。需要新的侧视、分层或超出面部遮挡限值的款式列在复核回执。

[逐物品画稿和原生帧证据](render-evidence.json) · [原生叠放预览](preview/01.png) · [装配清单](manifest.json) · [隔离安装、重装与逐字节恢复](fixture-receipt.json)

实机佩戴与节拍待验收。使用含 Pillow 的 Python 从仓库根目录运行下列命令可重建复验。

```powershell
python -B assets/native-client-world/spring-native-catalog-backpacks-motion-v1/prepare.py --category fpack --check --fixture
```

# 春节衣装的四向站走适配

116 件商城衣装完成四向站立和行走，共 232 条原生路径。以各款已装配的同编号商城原画为基础，按原生帧窗对肩、腰及衣摆做粗分段投影。保留原花纹、衣襟和甲片材质，背面用同款衣料补合。原生帧偏移、透明编码、复帧和镜像保留。原客户端的衣装层在各方向均位于脸层下方。

四向站走叠放逐款检查。24 件候选因轮廓贴合或原生附带区间仍需单独处理，编号和未通过位置均保存在同一份验收记录。

[116 件逐图路径与使用位置](ORIGINAL_ART.md) · [轮廓、挂点和逐帧预览](render-evidence.json) · [衣装与脸层顺序](overlay-audit.json) · [装配清单](manifest.json) · [隔离安装、重复应用和还原](fixture-receipt.json)

换装选择、对局播放和实际帧节拍仍待实机验收。仓库根目录使用具有 Pillow 的 Python 复验。

```powershell
python -B assets/native-client-world/spring-native-catalog-band-fitted-apparel-v1/prepare.py --check --fixture
python -B assets/native-client-world/spring-native-catalog-band-fitted-apparel-v1/audit.py --check
```

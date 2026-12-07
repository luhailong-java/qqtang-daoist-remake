# 林冲原生行走衣装

藏蓝衣襟、朱带与金边延续角色原创站姿。衣摆沿六拍步态摆动，袖口留在注册区域内。鞋缘和裤脚按同一批私有头身足资源中的靴子位置生成，每个方向双脚交替支撑。 [四向全身逐帧预览](../classics-lin-private-body-motion-v1/owned-role15-locomotion-preview.png)

两个私有行走 DIMG 各有 24 个原生位置。保留原图容器头、每帧像素模式、尺寸和带符号偏移。衣装沿用原有 `cloth11501_walk`，鞋缘沿用原有 `leg11501_walk`。候选需要和对应的私有头身足及脸部行走资源一起验收。 [资源清单](manifest.json) · [帧窗记录](source-registration.json)

在仓库根目录运行 `python -B assets/native-client-characters/player-pilot-v1/classics-lin-private-costume-motion-v1/prepare.py --check --verify-source` 可重放两组行走图像与源格式核对。

# 林冲四向站立头颈接缝

在原五层预览的接缝区域，右、背、左、前四向分别有 4、2、1、1 行低于 Alpha 8。保留角色坐标和全部挂点，在角色 15 私有脸层和衣层中，用本项目既有 v2 画稿的肤色和领口像素重新配准。解码后的四向轮廓在 Alpha 128 下都能沿相邻像素从下颌连到衣领。 [修补前后](collar-comparison.png) · [源头、偏移和坐标](manifest.json)

交付私有 `face11501_stand.img` 和 `cloth11501_stand.img` 候选，每条四个方向帧。复验逐帧比对原生窗口、偏移、色彩模式和非像素字节。新图使用既有项目画稿采样，本次未调用生图 API。

候选应随相匹配的原创头、躯干和头发层共同验收。左向头发窗口、脚部和枪的挂点仍待处理。本批未安装，实际站立渲染待实机验收。

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-lin-neck-collar-v3/prepare.py --check
```

加上 `--capture-source` 可同时复验本地固定原包的原生帧窗。随包记录的源档信息为非像素字节和轮廓统计。

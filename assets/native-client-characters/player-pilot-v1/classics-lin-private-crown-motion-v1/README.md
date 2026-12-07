# 林冲发冠原生四向动作

Role15 的发冠采用已经配准的原创藏蓝冠、金饰和发带。站立保留四个原生位置，走路沿用每个方向的六个位置。步态变化时发冠上部保持注册，下部发带按六拍微摆，最大位移 0.8 像素。原生行走播放时序与实际渲染待实机验收。 [四向逐帧预览](native-motion-review.png)

固定源档登记的 109 个角色文件中，默认站立及行走只有 Role15 使用 `hair11501`。两条原生 DIMG 的尺寸、方向顺序、带符号偏移、像素编码和容器帧头保持一致。行走 24 个位置保留源资源的 20 组不同画面和四处重复。 [绑定与源帧窗](source-registration.json) · [逐帧读回](render-evidence.json)

发冠轮廓沿用已有原创造型，背向面积与参考发层最大相差约 39%。眼镜、面部、共享头身足以及武器挂点各自仍有接入与验收缺项。本批交付发冠动作。 [既有原创发冠与越窗校正](../classics-lin-hair-registration-v3/README.md) · [组合站立试样](../classics-lin-composite-v4/README.md)

在仓库根目录运行 `python -B assets/native-client-characters/player-pilot-v1/classics-lin-private-crown-motion-v1/prepare.py --check` 可从已登记原画重放。固定源包齐全时可加 `--verify-source`。使用专用客户端路径传给 `--verify-client` 可核对安装前的原始注册。

# 清霄环的原生四向头饰

清霄环（道具 2938）沿用本项目原创库存画稿的青白玉环、暖金纹饰与四枚星芒。六相改变玉环的倾角和显露深度，星芒随步移动。原生帧窗保留玉环通透的环心。 [原创库存原画](../../items/head-adornments/icons/2938-ivory-cyan-angel-halo.png)

头饰登记的 `object/thadorn/thadorn76_stand.img` 和 `object/thadorn/thadorn76_walk.img` 各有 24 个位置。本批保持原生帧顺序、画窗、偏移和非像素字节，原有镜像和复用关系也逐帧保留。采用关羽和赵云的原创原生走姿图层叠放核对，48 组样本的 Alpha 32 和 Alpha 128 面部交叠均未超过对应原效果。实机播放与遮挡仍待验收。 [原生层合成预览](native-contact.png) · [逐帧读回与面部交叠](render-evidence.json)

指定客户端的两条松散路径已装配并通过逐帧读回。隔离副本通过预检、安装、字节读回、重装和原位恢复。 [可安装清单](clear-sky-halo-loose-overlay-v1/manifest.json) · [隔离验收](clear-sky-halo-loose-overlay-v1/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-clear-sky-halo-v1/prepare.py --check
```

附加 `--verify-source --fixture` 可按固定归档重跑隔离安装。附加 `--verify-client <目录>` 可只读核对指定客户端的两条头饰资源和角色图层顺序。

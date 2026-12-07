# 心意五二零与桃心留迹的原生脚印

心意五二零把原创金心图的纹样配准成两枚踏印。四向素材中的「5」和「20」保持正读。桃心留迹用原创桃红、金色双心绘制两枚踏印，保留原生横向镜像。 [心意五二零原画](../../items/footprints/icons/1042-hearts-520.png) · [桃心留迹原画](../../items/footprints/icons/1043-peach-heart-trail.png)

| 道具 | 原生路径 | 非空帧位 |
| --- | --- | ---: |
| 1042 心意五二零 | `object/footprint/footprint5_stand.img`、`object/footprint/footprint5_walk.img` | 48 |
| 1043 桃心留迹 | `object/footprint/footprint6_stand.img`、`object/footprint/footprint6_walk.img` | 48 |

两个四向六拍序列保持原生的 40 × 40 逻辑画布、逐帧窗口和偏移、非像素字节及透明度阶梯。心意五二零保留第四方向较亮的末帧。桃心留迹保留首拍较大、随后缩小并淡出的原生帧窗。动态图按展示节拍播放，实际生成频率与画面叠放仍待实机验收。 [双底色逐帧预览](native-contact.png) · [六拍动态预览](paired-fade-review.png) · [固定原生帧窗](source-geometry.json)

指定客户端的四条散装路径已装配并通过逐帧读回。隔离副本通过预检、安装、逐字节读回、重装和原位恢复。 [可安装清单](heart-pair-footprints-loose-overlay-v1/manifest.json) · [隔离安装回执](heart-pair-footprints-loose-overlay-v1/fixture-receipt.json) · [指定客户端回执](installation-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-heart-pair-footprints-v1/prepare.py --check
```

附加 `--verify-source --fixture` 可以从固定源归档重跑隔离安装。附加 `--verify-client <目录>` 可以只读核对指定客户端的四个原生资源。

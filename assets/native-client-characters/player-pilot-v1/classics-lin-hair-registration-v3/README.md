# 林冲左向发冠配准

左向发冠在 actor100 的 y24、x51 至 x59 有 9 个达到 Alpha 8 的越窗像素。私有发层原生窗口为 `[32,25,70,61)`。把冠尖整行移至 y25，冠顶下方的九行在原坐标内缩成八行并与 y34 以下的原画衔接。帽顶颜色、脸旁发丝和发尾仍使用既有原创画稿，角色挂点和像素窗口保持原值。 [越窗修补前后](left-crown-comparison.png)

原生四向解码后保留 9 个重新落位的冠尖像素。其余窗口外的像素均为不高于 Alpha 4 的原采样微弱余量，逐向统计写入清单。保持原模式、方向、尺寸、偏移和非像素字节。 [逐向原生清单](manifest.json)

本次调整既有原创发层，没有新增模型生成。候选和对应原创脸、领、头、躯干同时验收；共享层、脚部和武器挂点待独立处理，实际运行和用户目验待确认。

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-lin-hair-registration-v3/prepare.py --check
```

加上 `--capture-source` 可用固定原包复验非像素帧头。

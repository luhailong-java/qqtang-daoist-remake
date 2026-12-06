# 林冲触发动作

林冲收拳护身、提膝轻跃，再落地屈膝缓冲。以项目已有原创站姿为造型参考，生成两张透明母版，共十二个不同姿势。四肢、衣摆和脚下位置按原生窗口逐帧配准。 [24 帧原生预览](native-review.png) · [前半段生成记录](master-guard.png.generation.json) · [后半段生成记录](master-land.png.generation.json)

`object/cloth/cloth11501_trigger.img` 是 Role15 的默认触发层。保留单方向 24 个帧位、全部重复帧、100×100 演员画布和逐帧偏移。画面读回的透明轮廓边界偏差在 1 像素内，面积偏差在 8% 内。对应 `_m` 伴随资源加载语义仍待确认。 [逐帧清单](manifest.json) · [固定源窗口](source-geometry.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-lin-trigger-v1/prepare.py --check
python -B assets/native-client-characters/player-pilot-v1/classics-lin-trigger-v1/prepare.py --check --verify-source
```

默认触发动作已装入指定原生客户端，逐帧读回 24 个帧位。 [安装回执](installation-receipt.json)

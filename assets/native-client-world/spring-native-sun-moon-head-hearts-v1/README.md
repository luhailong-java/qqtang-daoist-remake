# 暖日心辉与清月心辉的原生头饰

日轮和月轮沿用本项目的原创库存画稿。金焰、月牙、粉玉心与星芒分别配准至四方向饰品帧窗，保留原生步态偏移，配以轻微角摆。月轮清除了库存画稿右侧的相邻图格碎点。 [日轮原画](../../items/head-adornments/icons/3931-warm-jade-sun-heart.png) · [月轮原画](../../items/head-adornments/icons/3932-ivory-jade-moon-heart.png)

| 道具 | 原生文件 | 非空帧位 |
| --- | --- | ---: |
| 3931 暖日心辉 | `object/thadorn/thadorn92_stand.img`、`object/thadorn/thadorn92_walk.img` | 48 |
| 3932 清月心辉 | `object/thadorn/thadorn93_stand.img`、`object/thadorn/thadorn93_walk.img` | 48 |

两件头饰的站立和行走资源各自使用同一四向六相序列。本批保留画布、每帧窗口与偏移、非像素数据、镜像与复用关系。用角色层原生坐标与图层顺序预览关羽、赵云的 96 组叠放，日轮的可见像素均在面部层之外，月轮在 Alpha 32 下最多与 4 个面部像素交叠，在 Alpha 128 下与面部层完全分离。实机触发、遮挡和播放待验收。 [四向原生合成](native-contact.png) · [逐帧验证](render-evidence.json)

隔离客户端已通过预检、换装、字节读回、重装和原资源恢复。指定客户端的四条路径已装配并通过逐帧解码读回。 [可安装清单](head-hearts-loose-overlay-v1/manifest.json) · [隔离安装回执](head-hearts-loose-overlay-v1/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-sun-moon-head-hearts-v1/prepare.py --check
```

附加 `--verify-source --fixture` 可按固定归档重跑隔离安装。附加 `--verify-client <目录>` 可只读核对指定客户端的四个资源是否保持固定原件或本批资源。

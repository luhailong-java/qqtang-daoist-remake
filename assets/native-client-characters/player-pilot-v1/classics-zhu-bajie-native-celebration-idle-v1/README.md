# 猪八戒原生待机与胜利动作

猪八戒（Role10）使用已通过静态核验的普通服装银行 `cloth11001`。待机为正面双脚站稳、轻呼吸并吹起玉珠，胜利为下蹲蓄力后垂直小跳。两组首帧和原生站立正面帧的 RGBA 逐像素一致。

| 动作 | 原生资源 | 类型化 ID | 帧位 / 独特画面 |
| --- | --- | --- | --- |
| 待机 | `object/cloth/cloth11001_wait.img` | `0x162af90b` | 12 / 9 |
| 胜利 | `object/cloth/cloth11001_win.img` | `0x162af90a` | 3 / 3 |

[原尺寸动作预览](native-action-review.png) 按 100×100 引擎坐标放置所有帧。原生 DIMG 的帧顺序、重复关系、尺寸、偏移、像素模式和非像素字节均保持。两组在 Alpha 8、32 阈值下的最大轮廓边界误差为 1 像素，最大可见像素面积偏差为 8.70%。[逐帧读回](frame-readback.json)

呼吸、胜利姿势与呼吸玉珠均由内置 ImageGen 制作。角色生成使用项目猪八戒原画与正面动作母版作为参考。[生成、裁切和合成记录](art-registration.json)

原生配置的 `win`、`wait` 槽位值分别是 11004、11006。两者启用对应动作，渲染器以站立服装 ID 11001 建立动作资源路径。原生路由证据含 Client.exe 指纹、二进制配置及原始资源散列。[服装动作路由](../classics-native-cloth-action-routing-v1/routing-evidence.json)

在仓库根目录使用 Python 3.14.3 和 Pillow 12.2.0 校验封存输出。

```powershell
python assets/native-client-characters/player-pilot-v1/classics-zhu-bajie-native-celebration-idle-v1/prepare.py --check
```

校验使用仓库内的原生帧编解码器、相邻套件的路由证据和已封存的正面站立帧。`--verify-source` 另读取 `.artifacts/reference-inputs/object.pkg` 与 `object.idx` 核对原始帧注册。`--verify-client <客户端目录>` 另核对实际客户端配置、封包资源与同名散文件，校验范围为静态读回。对局中的时序和显示仍需实机验收。

# 猪八戒原生落败、哭泣与触发动作

角色使用已核对的普通服装银行。落败与哭泣保留同一组原生位移和交替节奏，重新绘制正面的哭泣表情、跪姿和浅玉色泪流。触发从站姿收紧、短促蹲伏过渡到最后的压低姿势，动作重拍使用原生位移，较轻的脸部暖色变化保留原有的不同画面。

| 动作 | 资源 | 帧位 / 独特画面 |
| --- | --- | --- |
| 死亡 | `object/cloth/cloth11001_die.img` | 4 / 2 |
| 落败及哭泣 | `object/cloth/cloth11001_lose.img` | 4 / 2 |
| 触发 | `object/cloth/cloth11001_trigger.img` | 23 / 11 |

死亡与落败输出逐字节相同，符合两份原生资源的复用关系。三组保留原始 DIMG 帧顺序、重复位置、尺寸、偏移、像素模式和非像素字节。透明边界最大误差为 1 像素，最大可见像素面积偏差为 11.09%。死亡与落败的画布为 100×100，触发的画布为 85×85。 [原尺寸动作预览](native-action-review.png) · [逐帧读回](frame-readback.json)

角色母图由 ImageGen 基于项目已有的猪八戒原画及正面动作母版生成。泪流和末帧的细小水滴由配准脚本绘制。 [制作记录](art-registration.json) · [服装动作路由](../classics-native-cloth-action-routing-v1/routing-evidence.json)

使用 Python 3.14.3 和 Pillow 12.2.0 复验固化输出。

```powershell
python assets/native-client-characters/player-pilot-v1/classics-zhu-bajie-native-defeat-trigger-v1/prepare.py --check
```

`--verify-source` 另读取原始封包校验帧注册。`--verify-client <客户端目录>` 检查实际客户端的动作槽位、有效资源及同名散文件。读取校验通过后，仍需在实际对局中确认动作显示和时序。

三条普通原生路径已装入指定客户端，全部 31 个帧位已逐帧读回。 [实际安装回执](installation-receipt.json)

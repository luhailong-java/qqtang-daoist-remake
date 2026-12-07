# 诸葛亮原生落败衣层

诸葛亮闭眼、沉肩、抱住白羽扇，随后屈身、加重哭声并溅开浅青泪滴。两张画稿延续项目已有的黑金纶巾、玉绢云袍和朱腰带。 [透明绘制母图](master-v1.png) · [原生 1×／2× 对照](preview.png)

| 原生帧位 | 可见动作 | 尺寸与偏移 |
| --- | --- | --- |
| [第 0 帧](00-eyes-close.png) | 闭眼沉肩，泪弧初起 | 70×53，左上 `(15,28)` |
| [第 1 帧](01-bow-and-splash.png) | 屈身收扇，青泪增粗，水滴落地 | 74×50，左上 `(13,31)` |

原生 Role20 的落败槽启用值为 `12005`。衣层以站姿编号 `12001` 和 `actCry=8` 读取 `object/cloth/cloth12001_lose.img`。固定包的独立 `_cry` 与 `_lose` 条目来源字节相同，其独立调用仍待确认。 [角色与资源证据](routing-evidence.json)

两帧共用原生脚底 y81。按原窗口缩放时，横向相对纵向分别加宽约 18.1% 和 8.2%。读回的 Alpha≥8 和 Alpha≥32 可见包围盒与原帧一致，绘画面积偏差最多 11.46%，并实测两相的左右青泪均保留。DIMG 原有帧头、偏移、像素模式和非像素字节均通过原样复核。 [帧位与来源哈希](stock-overlay/manifest.json)

固定源包与整合诸葛亮胜利、30072／30076／30077 探险动作的装配副本均通过试装、解码读回、重复安装与字节级恢复。实机触发、节拍和用户目验待复核。 [固定包试装](stock-overlay/fixture-receipt.json) · [已装配包试装](verified-overlay/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-loss-v1/prepare.py --check --fixture
$snapshot = '.artifacts/online-art-20261206/original-result-adventure-isolation-7a57eec8'
python -B assets/native-client-characters/player-pilot-v1/classics-zhuge-liang-native-loss-v1/prepare.py --check --fixture --base-data "$snapshot/client/data" --base-receipt "$snapshot/combined.json"
```

使用宿主内置 ImageGen，一次绘制透明母图。模型和画质实际值由工具管理，本次回执未披露。 [实际提交的参考与用途](REFERENCE_IMAGES.md) · [提示词](prompt-v1.txt) · [工具提交](submission-v1.json) · [工具回执](result-v1.json) · [生成记录](master-v1.png.generation.json)

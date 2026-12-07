# 关羽原生胜利动作

关羽举拳、收拳和腾起三张已有原创画面，已配准到 Role1 的 `object/cloth/cloth10101_win.img`。三个原生窗及偏移依次为 `44×60 (28,21)`、`44×57 (28,24)`、`44×60 (28,14)`。沿用前两相的地面基准 y81，第三相的腾起画面抬高 7 像素。 [原生尺寸两倍预览](native-preview.png) · [动作清单](victory-fixture-v1/manifest.json)

| 帧位 | 画面与实际原稿路径 |
| --- | --- |
| [第 0 帧](frames/frame-00.png) | 举拳起势。 [关羽胜利首帧](../../../characters/classics-result-poses-v1/guan-yu/victory-01.png) |
| [第 1 帧](frames/frame-01.png) | 收拳过渡。 [关羽胜利中间帧](../../../characters/classics-guan-yu-result-transitions-v1/victory-mid.png) |
| [第 2 帧](frames/frame-02.png) | 拳势转为收势，原生帧窗抬高。 [关羽胜利收帧](../../../characters/classics-result-poses-v1/guan-yu/victory-02.png) |

本批只重采样原有画面。为适配三个原生窗，画面宽度相对原高宽比分别调整约 2.6%、8.6%、6.7%。编码保留原 DIMG 帧头、偏移、格式和全部非像素字节。A8 与 A32 可见边界偏差至多 1 像素，面积偏差至多 4.76%。 [首尾帧的逐图参考](../../../characters/classics-result-poses-v1/guan-yu/REFERENCE_IMAGES.md) · [中间帧的逐图参考](../../../characters/classics-guan-yu-result-transitions-v1/REFERENCE_IMAGES.md)

固定档案中的 109 份编号 INI 和 2 份编号 CFG 只有 Role1 默认调用该胜利衣层。`10104` 是开启胜利动作的槽位值，胜利资源键按站姿的基础编号 `10101` 取图。灰阶 `_m` 的使用条件和动画实际速度仍待实机验证。 [静态路由](routing-evidence.json)

原始封包和当前装配快照的隔离副本均已完成应用、解包读回、重复安装和恢复。实机和用户目验待完成。 [原始封包回执](victory-fixture-v1/fixture-receipt.json) · [当前装配候选](victory-candidate-v1/manifest.json) · [隔离装配回执](victory-candidate-v1/fixture-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-guan-yu-native-victory-v1/prepare.py --check --fixture
```

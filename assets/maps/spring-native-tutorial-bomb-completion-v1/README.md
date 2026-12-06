# 炸弹教程回放地图补齐

这批补齐 `bomb04_8.map` 剩余四条源图元路径，共七帧。

| 图元 | 原生帧 | 落地处理 |
| --- | --- | --- |
| 7003 看台一 | 258×80 | 两边的护栏和人物间距按核对过的六格跨度重新配准，保留六张脸各自的横向比例 |
| 7004 看台二 | 252×75 | 保留第二组助威动作，单独校正横向跨度与栏板 |
| 7007 左侧球门 | 41×118 | 恢复横梁高度，保留牙白门框和透明网孔 |
| 7010 红角旗 | 33×49 × 四帧 | 四个自有旗面姿态各自保留，旗底固定在同一位置 |

导出沿用固定源包的尺寸、帧索引、偏移、方向数及颜色模式。解码后七帧在 Alpha 8 和 32 两个阈值的四边范围都与记录的源数据一致，可见像素数偏差最多 4.62%。旗底的阈值边界四帧一致。原生实机播放和画面验收待记录。 [原生比例预览](native-contact.png) · [导出清单](manifest.json) · [源几何核对](source-geometry.json)

本批沿用项目已有的原创助威组图、第三版球门和第三版角旗母图派生的四帧。修整均从自有画稿像素重建。 [看台一](../bomb/pieces/7003-spectators-own-01.png) · [看台二](../bomb/pieces/7004-spectators-own-02.png) · [球门](../bomb/pieces/7007-goal-left-v3.png) · [四帧角旗来源](../bomb/animation-candidates/7010/README.md)

```powershell
python -B assets/maps/spring-native-tutorial-bomb-completion-v1/prepare.py --check
python -B assets/maps/spring-native-tutorial-bomb-completion-v1/prepare.py --check --verify-source
```

第二条命令从本机固定参考包核对帧窗口和地图位置记录。

四条路径已装入指定原生客户端，并逐帧读回。该教程地图已识别的九个站立图元现全部采用项目自有画稿。 [实际安装回执](installation-receipt.json)

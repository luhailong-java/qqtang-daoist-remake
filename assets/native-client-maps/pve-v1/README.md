# PVE 原生地图候选

2026-11-15。将现有自有道家 Q 版绘画的完整四倍注册帧降采样，导出70件严格DIMG单帧候选。原尺寸、帧偏移、地图对象偏移、足迹和gridAttr保留；没有新调用图像模型。来源为用户提供的社区QQTang-Local固定样本，不能改称已认证的腾讯原件。

70件原生编码后的不透明类别及Alpha≥8包络与参照相符，61件不透明、9件含透明。213份绘画和来源证据已核验，其中包含18242复用矿洞4028时的中介来源和母图。格式转换不证明原时序、挂点、对象识别、遮挡或运行显示已验收。

**默认安装58件。** 18217–18228共12件源砖块被候选分类器误分成青蓝石地，问题标记为`source-brick-object-classified-as-blue-slate-ground`，排除安装，保留候选待修。不能用尺寸及Alpha相符将其记为完成。

65件候选各保留三条美术警告，完整编号和来源见[清单](manifest.json)：

- `source-region-classification-not-visually-accepted`
- `original-alpha-resolution-resampled-not-native-HD-contour`
- `texture-joins-not-yet-verified`

这些是待验条件，没有数值通过阈值。默认子集内仍有53件携带上述警告；透明包络技术资格不表示高清轮廓、分区或地图接缝已通过。49件有源地图使用记录、21件没有，记录不等于实际运行分支证明。

[候选联系图](candidate-contact.png) · [参照联系图](source-contact.png) · [源合同](source-contract.json) · [转换计划](../../../docs/native-map-pve-conversion-plan-20261115.json)

使用带Pillow的Python：

```powershell
python -B scripts/build-native-pve-art.py --check
python -B scripts/merge-native-map-batches.py --check
python -B scripts/build-native-art-bundle.py --check
```

安装须使用[统一包](../../native-client-bundle/review-v1/README.md)，保留此前UI、库存、头饰和地图替换。实际安装回读另见[11月15日回执](../../../docs/native-client-installation-20261115.json)。所有视觉、几何、原时序和运行验收状态保持false。

# 野外朱红五芒印

野外地图 `field15_8.map` 的图元 17026（目录 115）出现在第 1 层的 `(13,1)` 和 `(1,11)`，均按零起始坐标计。保留现有道家 Q 版朱漆五芒盘，以四道外沿卷云、三道卷云和两道卷云组成收放循环。盘面本体在三相中的不透明像素逐像素一致。

| 原帧位 | 画面 | 导出 RGBA | 帧偏移 |
| --- | --- | --- | --- |
| 0 | [宽幅四纹](00-broad.png) | 208 × 208 | `(-5,-6)` |
| 1 | [三纹中势](01-mid.png) | 192 × 192 | `(-3,-4)` |
| 2 | [双纹静相](02-quiet.png) | 168 × 168 | `(0,-1)` |
| 3 | 引用帧位 1 | 192 × 192 | `(-3,-4)` |

图元占地 1 × 1，图元偏移 `(6,7)`，源帧位 1 和 3 的原始编码及偏移相同。规则和地图布局沿用现有记录。 [实际地图数据](../../../references/qqtang-map-data/maps/field15_8.json) · [源帧元数据](../../../references/qqtang-map-data/motion-contract/metadata-batches/batch-04/entry-1589-elem26_stand.metadata.json)

[原生 DIMG 候选](elem26_stand.img) 对应包内路径 `object/mapElem/common/elem26_stand.img`。按已核对的原包索引解码，校验原始 DIMG SHA-256 `ffa14f2328dc6b5730e02b1f18f84de619dc0be2567ffdf092999e371274a9e2`。四帧使用完整注册窗降采样，以原有 RGB565 加 Alpha 编码。文件保留原始容器的所有非像素字节、声明画布、帧窗、偏移、帧位 1/3 内容别名，独立解码色差在格式量化范围内，透明度范围均为 0–255。 [容器复查依据](native-framing.json) · [逐帧导出和原生读回](manifest.json)

在源野外草地与浅底检查了 40、64 像素格，图集切回的像素和 APNG 每帧均已复查。350／190／250／190 毫秒是离线预览节拍。正式节拍、原生运行原点、上屏及目验待验证。 [缩放预览](scale-preview.png) · [循环回放](seal-preview.apng) · [图集](seal-atlas.png) · [逐图实传参考](REFERENCE_IMAGES.md)

从仓库根目录用支持 Pillow 的 Python 执行：

```powershell
python -B assets/maps/spring-red-five-point-seal-v1/prepare.py --check
python -B assets/maps/spring-red-five-point-seal-v1/prepare.py --check --read-source-framing
```

第二条额外复读 `.artifacts/reference-inputs` 内的固定源包与索引，核对压缩段、原始容器及非像素字节。两条命令均只读。

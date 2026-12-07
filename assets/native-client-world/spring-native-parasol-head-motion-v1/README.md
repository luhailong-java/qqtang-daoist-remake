# 荷露玉伞与绯绢喜伞的原生四向头饰

荷露玉伞（道具 4134）的青叶、水珠和绿玉柄沿用项目原创画稿。绯绢喜伞（道具 4499）的朱红伞面、金色伞骨、流苏和珠饰也出自已有原画。两件分别按原生站走帧窗安排伞沿起伏、伞面倾转及伞柄收束。 [荷露玉伞原画](../../items/head-adornments/icons/4134-jade-lotus-leaf-umbrella.png) · [绯绢喜伞原画](../../items/head-adornments/icons/4499-red-silk-wedding-parasol.png)

| 道具 | 原生路径 | 非空帧位 |
| --- | --- | ---: |
| 4134 荷露玉伞 | `object/thadorn/thadorn74_stand.img`、`object/thadorn/thadorn74_walk.img` | 48 |
| 4499 绯绢喜伞 | `object/thadorn/thadorn96_stand.img`、`object/thadorn/thadorn96_walk.img` | 48 |

两个四向六拍序列各自保留原生站走双份、帧窗、偏移、非像素字节、左右镜像和帧复用。荷露玉伞保留 DIMG 65536 的 RGB565 与 Alpha32，绯绢喜伞保留 DIMG 65537 的 BGRA。使用关羽和赵云的原生层顺序核对 96 组叠放。各组 Alpha 32、Alpha 128 的面部交叠均未超过对应原件。实机播放与装备层叠放待验收。 [四向合成预览](native-contact.png) · [原生帧窗](source-geometry.json) · [逐帧面部交叠](render-evidence.json)

四条松散资源路径已在指定客户端通过安装、重装和逐帧读回。隔离副本的预检、安装、读回、重装和还原通过。 [可安装清单](parasol-head-loose-overlay-v1/manifest.json) · [隔离安装回执](parasol-head-loose-overlay-v1/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-parasol-head-motion-v1/prepare.py --check
```

附加 `--verify-source --fixture` 可用固定归档重跑隔离安装。附加 `--verify-client <目录>` 可只读核对指定客户端的四条资源路径。

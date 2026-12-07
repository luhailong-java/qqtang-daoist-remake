# 青云、竹影与金蹄脚印

三款已登记脚印使用各自的原创库存画稿，提取青玉鞋底、竹影熊掌和金蹄纹样，再以短叶痕和小光点完成动态尾迹。逐方向在原生 40 × 40 画布上查看亮起、减淡和消散的各个位置。 [逐帧预览](native-contact.png) · [五拍回放](fade-preview.apng)

| 道具 ID | 原创名称 | 原生路径 | 帧位 |
| --- | --- | --- | ---: |
| 400 | 青云微步 | `object/footprint/footprint1_stand.img` | 20 |
| 401 | 竹影熊猫印 | `object/footprint/footprint2_stand.img` | 20 |
| 419 | 金蹄踏云 | `object/footprint/footprint4_stand.img` | 20 |

固定目录和指定客户端都通过三条路径的只读核验。每份原生 DIMG 有四组方向与五拍，保留源帧头、像素模式、逐帧尺寸和偏移、独立图像关系，以及准确的可见像素数和透明度档位。青云与竹影各方向淡出，金蹄第四组保留原来的亮起顺序。样片每拍取 110 毫秒用于审看，实际生成频率、遮挡和引擎播放待实机验收。 [帧窗和原生登记](source-geometry.json) · [导出清单](manifest.json)

三条路径已通过隔离安装、重装和字节级回退，并在指定客户端逐帧解码读回。 [隔离回执](starter-footprint-loose-overlay-v1/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

便携核验使用本目录、三份原画 PNG、Pillow 及现有原生编解码脚本。可追加 `--verify-source` 复查固定归档与装备目录，或追加 `--verify-client $clientRoot` 只读复查指定客户端。

```powershell
python -B assets/native-client-world/spring-native-starter-footprints-v1/prepare.py --check
python -B assets/native-client-world/spring-native-starter-footprints-v1/prepare-install.py --check --fixture
```

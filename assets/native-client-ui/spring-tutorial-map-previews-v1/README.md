# 春节原生教程地图缩略图

四张原创课程地图小图分别用开阔场、拐角台、金石环和纵向通道表现不同课件。统一使用浅玉铺石、暖象牙护栏、梅花及朱砂灯笼，缩到客户端目标的 150 × 125 像素仍保留各自的大轮廓。课件小图是道场示意，不提供格点导航。 [原生解码尺寸对照](contact.png)

| 原生资源 | 原生补丁 | 解码画面 |
| --- | --- | --- |
| `map/tutorial01_1.img` | [DIMG](patch/map/tutorial01_1.img) | [开阔场](decoded/tutorial01_1.png) |
| `map/tutorial02_2.img` | [DIMG](patch/map/tutorial02_2.img) | [拐角台](decoded/tutorial02_2.png) |
| `map/tutorial03_1.img` | [DIMG](patch/map/tutorial03_1.img) | [环形场](decoded/tutorial03_1.png) |
| `map/tutorial04_1.img` | [DIMG](patch/map/tutorial04_1.img) | [通道场](decoded/tutorial04_1.png) |

四条目标均为固定 QQTang-Local 样本中已有的松散资源。每条原件的 SHA-256、长度、版本、偏移、画布声明与像素模式都保留在源合同，编码时替换完整像素负载并逐字节保留头 68 字节。同名 `.map` 保持原字节，实际地图、碰撞和课件流程沿用安装现状。 [源合同](source-contract.json) · [可直接交给原生安装器的松散资源清单](manifest.json)

在仓库根目录执行 `python -B assets/native-client-ui/spring-tutorial-map-previews-v1/prepare.py --check`，可重编码并复验源及生成记录、四张补丁与原生解码 PNG。追加 `--fixture --verified-on 2026-12-06` 可重放隔离夹具的预检、安装、重复安装和还原。夹具的四个 `.map` 及不可执行占位文件均逐字节保留。此回执覆盖隔离的静态字节验证，用户客户端中的显示和视觉验收待实测。 [隔离夹具回执](fixture-receipt.json) · [逐图实传参考及提示](REFERENCE_IMAGES.md)

# 鸡羽小背翼的原生站立与行走

物品 112 在两份原生配置中登记为 `fpack/14`。本批为它的站立和行走补齐四向六拍，共两条原生散文件和 48 个非空帧位。金色短翎、白绒、玉扣和朱穗来自项目库存原画。翎尖随六拍收展，侧身显示一侧翅翼，另外两向展开双翼。 [原生帧序](native-contact.png) · [动作预览](native-motion.png)

每条路径保留 24 个独立画面。左右六对经原生解码验证为精确镜像。两条路径共用源文件原有的帧头、像素格式、100×100 画布和挂点偏移，并沿用原生 `fpack_z` 的四向叠放。装配清单逐帧登记原生回读 PNG 和哈希。 [源路径与原画证据](source-geometry.json) · [逐帧透明度与偏移](render-evidence.json)

在仓库根目录运行隔离复验。加上 `--verify-client $clientRoot` 可只读核对活动配置、封包优先级和两条图像路径。

```powershell
python -B assets/native-client-world/spring-native-fpack14-feather-wings-v1/prepare.py --check --verify-source --fixture
```

隔离副本已完成两条资源的预检、装配、读回、重复装配和逐字节回滚。动作预览采用 110 毫秒逐帧展示，人物实际合成与播放节奏待实机验收。 [原生装配清单](manifest.json) · [隔离回执](fixture-receipt.json)

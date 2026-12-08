# 城市与对局的原生足迹

其余 66 件已有原创背包画稿的脚印现已完成世界四向展示，覆盖 120 条站立或行走路径及 2,880 个帧位。原生登记包含 54 对两态路径和 12 条单态路径，各路径按原先右、上、左、下的四组六帧接入。此前装配的 8 件与 12 条路径沿用既有交付。[逐图实际路径与用途](ORIGINAL_ART.md) · [选择与库存读回](selection.json) · [原生装配](manifest.json)

每款画稿采用同编号的春节 Q 版原创库存原画。成对的落印按原生印位描画，能独立分开的印章分别配准。一体的花纹、云带与符阵保留原画构图。需要旋转的鞋底、地裂与符纹根据原生光栅的朝向和落点数据变形。每个独立的印位随脚步有小幅光泽变化。像素颜色与透明形状均来自项目原创。原生参考用于读取画窗、偏移、镜像、复帧和各帧的透明度阶梯。两种原生容器及时间相关字节均得到保留。[逐帧位置、衰减和画稿回执](render-evidence.json)

固定源隔离预检、安装、读回、第二次应用与恢复均已通过。两种常见地图底色上的四向预览检查了落印可读性。实机触发节奏和并发叠放待验收。[隔离回执](fixture-receipt.json) · [预览 1](preview/01.png) · [预览 2](preview/02.png) · [预览 3](preview/03.png) · [预览 4](preview/04.png) · [预览 5](preview/05.png) · [预览 6](preview/06.png) · [预览 7](preview/07.png) · [预览 8](preview/08.png)

```powershell
python -B assets/native-client-world/spring-native-catalog-footprints-motion-v1/prepare.py --check --fixture
```

以 `--verify-baseline <combined.json>` 额外核对该已取证隔离目录中的 120 条固定原路径及相邻客户端的原生索引、数据包。

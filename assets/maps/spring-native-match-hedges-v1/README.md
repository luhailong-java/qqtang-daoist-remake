# 比赛场原生左右花墙

左右花墙沿用同编号原创石边与花篱。采用赛事门楼已使用的草地底层，保留 40 × 360 不透明画面、原生编排和左右方向。2 条资源分别在 25 张地图的 `[0,4]` 和 `[14,4]` 绘制，共 50 处放置。 [原尺寸联排](arena-native-contact.png) · [地图与源帧证据](source-geometry.json)

联排使用项目已装入的试武门和 13 × 8 石地。`match19_6` 的侧边没有负值占地记号，其他比赛图每侧保留八个。画面实速及实际叠放待实机验收。

从仓库根目录运行 `python -B assets/maps/spring-native-match-hedges-v1/prepare.py --check` 可复验产物。固定源样本可加 `--verify-source`，也可通过 `--verify-client-maps` 核实指定客户端的地图文件。

两侧花墙均已写入指定原生客户端并读回。 [安装回执](installation-receipt.json)

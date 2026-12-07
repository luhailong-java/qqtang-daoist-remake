# 沿地雷击与局部散弧

降雷会先聚成一条白蓝尖光，再向下贯穿。散弧只在触地点撬出短促分叉，经过亮峰后收成两点余辉。深浅底都检查了原生尺寸下的主次亮度。

| 原生资源 | 每张原生图的用途 |
| --- | --- |
| `object/magic/magic0020.img` | [聚光](20/frame-00.png) · [首次折转](20/frame-01.png) · [主干展开](20/frame-02.png) · [分叉下降](20/frame-03.png) · [接近地面](20/frame-04.png) · [主干全长](20/frame-05.png) |
| `object/magic/magic0039.img` | [预热微点](39/frame-00.png) · [侧向短弧](39/frame-01.png) · [次分叉](39/frame-02.png) · [接触亮点](39/frame-03.png) · [全亮分叉](39/frame-04.png) · [内弧回收](39/frame-05.png) · [边缘残辉](39/frame-06.png) · [余火消散](39/frame-07.png) |

降雷主轨由 `effect/leidian1.eff` 以 66 毫秒选帧。散弧由同一效果的两条并行轨以 45 毫秒选帧，还用于 `effect/emo.eff` 与 `effect/shandiandikang.eff` 的 100 毫秒轨。沿用原生偏移、时钟、结构字节及 A8／A32 边界和覆盖面积。 [深浅底对照](native-contact.png) · [三份配方及逐帧证据](render-evidence.json) · [实际安装读回](installation-receipt.json)

每次生成实际传入既有原创雷提示和云爆画稿。 [降雷母版](descending-bolt-master.png) · [生成记录](descending-bolt-master.png.generation.json) · [散弧母版](local-discharge-master.png) · [生成记录](local-discharge-master.png.generation.json)

隔离安装、解码、幂等和还原通过，正式客户端里的时序、命中反馈和叠层待实机验收。

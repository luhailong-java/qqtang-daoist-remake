# 松籽栗灵与卷枝藤童

松籽栗灵（30007 → 96 / 29601）覆盖魔法王国 1604 的 8 个放置，卷枝藤童（30010 → 97 / 29701）覆盖 1605 的 7 个放置。分流只改相关怪物的外观字段，保留位置、属性和行为。 [原生装配清单](appearance-manifest.json) · [安装、重复安装及精确恢复](appearance-fixture-receipt.json)

| 原画 | 游戏中用途 | 实际参考与输出回执 |
| --- | --- | --- |
| [松籽栗灵待机](30007-idle.png) | 栗壳、嫩芽与木匙，双脚站定并短促眨眼 | [生成回执](30007-idle.png.generation.json) |
| [松籽栗灵走姿](30007-walk.png) | 东、北、南三机位交替承重，保持根足和弧形木匙 | [生成回执](30007-walk.png.generation.json) |
| [松籽栗灵背向换脚](30007-rear-repair.png) | 北向后半步保持右足抬起、左足承重，随后贴近落脚线 | [生成回执](30007-rear-repair.png.generation.json) |
| [松籽栗灵退场](30007-ends.png) | 两相失衡后伏低，最终收束为栗壳片与叶尖 | [生成回执](30007-ends.png.generation.json) |
| [卷枝藤童待机](30010-idle.png) | 藤叶与短柄如意随呼吸微动，保留正向眨眼 | [生成回执](30010-idle.png.generation.json) |
| [卷枝藤童走姿](30010-walk.png) | 三机位交替步态，保持旋纹根冠、卷藤与如意 | [生成回执](30010-walk.png.generation.json) |
| [卷枝藤童背向换脚](30010-rear-repair.png) | 北向后半步切换承重脚，右足抬起、落下，如意保留 | [生成回执](30010-rear-repair.png.generation.json) |
| [卷枝藤童退场](30010-ends.png) | 失衡、低伏，并消隐为少量藤片与玉叶 | [生成回执](30010-ends.png.generation.json) |

每只采用原生 6 槽待机、24 槽四向行走与 12 槽退场，共六条银行、84 个非空帧位。退场保留最初两相交替三遍，随后六个独立画面沿原生画窗逐步伏低。西向沿用原生东西镜像，保留帧偏移、编码和落脚范围。实际对局节拍待实机观察。 [栗灵待机](96/stand-contact.png) · [栗灵走姿](96/walk-contact.png) · [栗灵退场](96/die-contact.png) · [藤童待机](97/stand-contact.png) · [藤童走姿](97/walk-contact.png) · [藤童退场](97/die-contact.png) · [逐帧原生证据](render-evidence.json)

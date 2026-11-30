# 林冲默认黑眼镜：mouth11501绑定与空层证据

结论：准备一个仅改默认外观绑定的候选，从`object/player/player15.ini`的`[walk]`、`[stand]`各删除一整条`mouth=11501`。本次只在内存计算候选和SHA，未写INI或客户端。保留可选装备/图像数据；不写mouth=0，不把IMG清成Alpha0，不把去眼镜计作新画的透明素材。原宿主对修改后缺省键的处理仍未验证。

独立按大小写不敏感枚举109份玩家数字INI（包含13份Player大写文件名），共799个section。只有Role15的walk/stand两处显式mouth=11501，其余797个section省略mouth，另108份玩家INI整份都没有mouth字段。没有空值、0、-1、None或null的INI实例。逐文件/字段与既有109INI证据及消费者合并图一致。

| 目标 | 存储 | 原SHA256 | 默认消费者 |
|---|---|---|
| object/mouth/mouth11501_stand.img | object.pkg；无松散副本 | `87275af92d763156b071678caddacd2d3259f215acb05dc90d246cc88ed2a03f` | Role15 / stand |
| object/mouth/mouth11501_walk.img | object.pkg；无松散副本 | `8a30d35f586a7e48f3c51ed9b9176caa8e526ec58cec55c3e282dee9c74c639c` | Role15 / walk |

两个源图像是黑圆框眼镜，不是嘴或胡须；源四向接触图已实际打开，4张成员完整RGBA逐字节等于原packed图帧。两文件在292条世界mouth路径中没有整字节相同的其他文件，这不证明所有动态消费者唯一。共享head1/body1、其他玩家默认层不需改。hair/face/cloth/leg也使用11501数字，但命名空间不同，禁止全局替换该数字。

4份装备目录有界解析：version163的item/commodity PYC分别967/966行，mouth0行、mask44行（45..95）；version848的PY分别2947/3002行，mouth各145行（1..229）、mask0行。全部没有catalogId或resourceNumber=11501，没有mouth11501库存图标；不推断mask与mouth是源别名。292条世界mouth路径共146编号，145常规编号外另有默认11501；没有mouth0/mouth-1资源。

13份源UI PYC只作有界常量/指令数据解析，没有执行、导入或重编译原PYC，未见整数或字符串11501。uiShop.setNudeState存在独立mouth键；静态指令显示清预览调用shopPlayer_wear(type,0,0,0)，并把useItems的mouth键用全局名None初始化。这是装备预览API证据，不是INI mouth=0或空值的证据，也不排除引擎计算ID/读取INI。

## 精确候选（未应用）

- 松散路径：`object/player/player15.ini`；没有packed INI目标。
- 原SHA256：`6d9478a68a04751d15b7fe71111708618be5e76e243f3449c960f41a92b3ae9c`；313字节，ASCII/UTF-8兼容，无BOM，行尾`0d0a`。
- 候选SHA256：`94859845ed9550b046c0ac9096cf9e8a0edeaaccf7330d9291527653a1e436c9`；287字节。
- `[walk]`移除原字节`[80,93)`，原行hex`6d6f7574683d31313530310d0a`，替换长度0。
- `[stand]`移除原字节`[174,187)`，原行hex`6d6f7574683d31313530310d0a`，替换长度0。

内存重新解析证明只少这两个mouth字段；其他section/数值及所有保留字节完全不变。原22条默认层绑定变为20条，去除2条饰物绑定计0张新画稿。根线程后续核精确原SHA、可逆备份原INI、仅删除两条原位置整行并校验候选SHA；完整新林冲候选未齐之前先不应用。

全部mouth图像（含11501）、145库存图标、装备表、其他108个INI、hair/face/cloth/leg11501、player_z.ini层序及EXE/DLL/PYC均保留。静态候选能保留这些数据，实际加载与换装仍待原宿主验证；特殊动作cloth整身图的替换另算。

[完整消费者/目录/UI/源像素证据](../assets/native-client-characters/player-pilot-v1/classics-production-plan-20261129/mouth-consumer-evidence-20261130.json) · [候选摘要JSON](CLASSICS_LIN_DEFAULT_MOUTH_BINDING_20261130.json)。

## 实际查看图像

- `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-production-plan-20261129\source-role15\guides\role15-stand-mouth.png` — Actually opened source four-pose black eyeglasses contact, not mouth/beard。
- `E:\work\qqtang-daoist-remake\assets\characters\classics-masters-v1\lin-chong\master-rgba.png` — Actually opened approved-direction Lin master with complete eyes/brows/short beard and no glasses。

源眼镜接触图的4张原始成员绝对路径与完整RGBA哈希在完整证据visualSourceReadback/compositeOriginals逐一列出。没有生成/编辑新图，imageModelCalls=0。

# 玉翅蜂童、墨鳞蟠童和砂壶驼王的探险动作

玉翅蜂童（30060）保留 1611 的普通怪物放置，墨鳞蟠童（30070）与砂壶驼王（30092）保留 1622、1632 的首领标记。角色分别接入 59、196、197，衣层为 25901、39601、39701。每套包含六拍待机、四向 24 拍行走和九拍上浮退场。待机及步态保留 120×130 的画窗，退场保留 120×192 原生画窗与逐帧偏移。

| 原画 | 实际用途 | 提示、参考及输出记录 |
| --- | --- | --- |
| [玉翅蜂童待机](30060-idle.png) | 六拍静候，保留双触角、蜂翅与木勺。 | [回执](30060-idle.png.generation.json) |
| [玉翅蜂童四向行走](30060-walk.png) | 交替落足、背向迈步与正面步态，侧面适配原生东、西两向。 | [回执](30060-walk.png.generation.json) |
| [玉翅蜂童退场](30060-ends.png) | 头顶的蜂童形余影离开本体，升起并渐淡。 | [回执](30060-ends.png.generation.json) |
| [墨鳞蟠童待机](30070-idle.png) | 六拍表情和轻呼吸，保留双角、卷尾和木令。 | [回执](30070-idle.png.generation.json) |
| [墨鳞蟠童四向行走](30070-walk.png) | 作东向、背向、正向步态，沿用原生东西镜像。 | [回执](30070-walk.png.generation.json) |
| [墨鳞蟠童退场修绘](30070-ends-redraw.png) | 双角小龙余影从闭眼本体上方逐拍升起。 | [回执](30070-ends-redraw.png.generation.json) |
| [砂壶驼王待机](30092-idle.png) | 六拍表情和呼吸，保留低矮壶盖形驼峰。 | [回执](30092-idle.png.generation.json) |
| [砂壶驼王四向行走](30092-walk.png) | 加重落脚，保留木勺及正、背向可辨的双驼峰。 | [回执](30092-walk.png.generation.json) |
| [砂壶驼王退场](30092-ends.png) | 本体固定脚点，驼形余影逐拍升起并渐淡。 | [回执](30092-ends.png.generation.json) |

| 角色 | 待机 | 走姿 | 退场 |
| --- | --- | --- | --- |
| 玉翅蜂童 | [原生帧](59/stand-contact.png) | [东、北、西、南](59/walk-contact.png) | [九拍序列](59/die-contact.png) |
| 墨鳞蟠童 | [原生帧](196/stand-contact.png) | [东、北、西、南](196/walk-contact.png) | [九拍序列](196/die-contact.png) |
| 砂壶驼王 | [原生帧](197/stand-contact.png) | [东、北、西、南](197/walk-contact.png) | [九拍序列](197/die-contact.png) |

[角色、关卡和原生资源清单](appearance-manifest.json) · [逐帧来源与足点](render-evidence.json) · [隔离安装、重复读回与还原](appearance-fixture-receipt.json)

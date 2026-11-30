# 20位经典英雄 UI 同步：92条精确路径候选

用户批准关羽、林冲、孙悟空预览的样貌和道家Q画风，明确替换旧原创人物。独立透明母版及其UI取景尚未获得单独用户验收；原生运行/原时序/挂点仍待验。

20个具体角色对应92条精确路径、110个非空帧。18个角色各有房间展示/头像/名字和商城横条/名字；Role10/11只有有证据的PVE头像。随机23不是新人物；Role12=ls不在当前20槽。

Role3=xq、1=xwk、15=wll是固定源别名与RoleID的静态关系；将它们分别改作孙悟空、关羽、林冲是本项目新制作安排，不是源角色姓名识别。

源合同：`assets/native-client-ui/classics-character-portraits-v1/source-contract.json` SHA256 `4649b0527560499ed406bdd9d8118bf3716f9b14c7d20b4f2e68296fb5ba517b`。当前候选：`assets/native-client-ui/classics-character-portraits-v1/manifest.json` SHA256 `59a52533b93ef1ce8e33da617c259d819e433c3d86504071ced6ce7d5069ee91`。

源合同保留首次准备时仅三人已分配的历史字段与SHA；当前20人分配独立绑定roster.json和20份不可变派生job，不把历史pending字段冒作当前导出进度。

所有头像/整身展示/名字窗口保留原DIMG头、声明画布、帧数方向、每帧尺寸、偏移、像素模式和全部非像素字节。头像取景可明确省略躯干/兵器；整身展示使用完整RGBA画布等比缩小，不裁衣摆、足部或兵器。逐裁口、丢弃面积、原Alpha质量及目标采样参数见derivations.json，不借用旧Alpha外形。

原生文字使用本机Microsoft YaHei字体栅格化，实际字体绝对路径/字节哈希、字号和文字框逐帧记录。字体本体不复制或重新分发。

## 20角色同步清单

| RoleID | 原生别名 | 旧自有名（待替换） | 新身份 | 路径数 |
|---:|---|---|---|---:|
| 1 | xwk | 山岳 | 关羽 | 5 |
| 2 | tt | 莲花 | 貂蝉 | 5 |
| 3 | xq | 冰剑 | 孙悟空 | 5 |
| 4 | cl | 火符 | 赵云 | 5 |
| 5 | bbl | 天音 | 小乔 | 5 |
| 6 | hy | 雷法 | 唐僧 | 5 |
| 7 | mly | 炼丹 | 武松 | 5 |
| 8 | hwz | 竹弓 | 孙尚香 | 5 |
| 9 | boy | 道童 | 宋江 | 5 |
| 10 | cbz | 星阵 | 猪八戒 | 1 |
| 11 | xz | 玄龟 | 鲁智深 | 1 |
| 13 | kl | 松翁 | 刘备 | 5 |
| 14 | nz | 玉匠 | 孙二娘 | 5 |
| 15 | wll | 纸鸢 | 林冲 | 5 |
| 16 | yy | 赤砂 | 张飞 | 5 |
| 18 | yd | 赤枪 | 扈三娘 | 5 |
| 19 | ld | 唤雪 | 女儿国王 | 5 |
| 20 | ge | 水龙 | 诸葛亮 | 5 |
| 21 | tb | 灵篆 | 沙僧 | 5 |
| 22 | girl | 月影 | 铁扇公主 | 5 |

## 命名空间与未完成边界

PVEBossInfo.m_iImageID格式化icon_%d.img，不等于RoleID或NPC/玩家INI号。15个数字头像及xxm/zjl保持另列未知身份；不把库存吉祥物或活动人物一概改作英雄。uiGame模板初始icon_xq也不证明Boss属于Role3。

13个固定源UI常量树经惰性解析，原PYC没有执行/导入。uiRoom/uiShop/uiGame给出上述角色路径；本次扫描未在uiSelRoom/uiSelSect/uiMain取得另一个有RoleID的人像图绑定。大厅世界小人属于player分层动作范围。默认资料GIF和宣传图中的旧英雄另作依赖审计，不能用92路径冒充整个UI人像完成。

## 接续与复现

`python -B scripts/build-native-classics-portraits.py --prepare --check` 只读复现20角色绑定、92原路径/源帧与旧自有对照。

`python -B scripts/build-native-classics-portraits.py --export --check` 只读复现20角色92路径/110帧。20份jobs/role-xx-derive-v1.json明确各自取景；根构建器负责精确选择替换同路径旧SHA。

29×18商城姓名槽的四字全名采用7px字体及显式6px字距，完整保留四字并记录nativeSmallTextWarning。原生固定尺寸限制仍在，后续手游应重新排版。

新批不修改login-v1、原PYC/INI、Git、客户端或aggregate。通用宣传旧人像和世界角色连续动作仍待制作；所有候选visualAccepted/nativeRuntimeVerified/fullGameArtComplete=false。三国志11游戏专有美术不作为参考。

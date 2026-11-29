# 原生商品展示文字主题 v1

仅固定 ZIP 内 object/itemCFG.pyc、object/commodityCFG.pyc 及各自同名 .py 的 name/description 字符串：QQ堂/qq堂→灵葫大作战，酷比→灵伴。PYC135/134 条旧标记中分别改 128/127 条，共 255 个序列化常量；每 PYC 7 条含礼品邮寄 URL 的描述整条保留（共 14 条）。两个源码独立识别 2947/3002 个原始行，分别修改 231/238 个 name/description token，共 469 个；源码不含 URL，每份各 1 条腾讯游戏/游戏人生资格描述保留待证，未强改机构/外部服务文案。

所有命中常量的惰性引用都位于对应 catalog tuple[2]/[3]；严格识别有限字面量构造语法，拒绝调用、跳转、比较或未知操作码。UI 消费证据见 plan.json：item[2] 名称、item[3] 提示文字、commodity[3] description。每 PYC 包含 15 条小写 qq堂 拼写，统一为灵葫大作战；源常量均为 GBK bytes，序列化 s 类型不变，解析器同样严格支持 u 类型但未虚构 Unicode 命中。源码里的酷比宝石按既有货币主题改灵玉；其他酷比改灵伴。其他固定 ZIP PYC 仅有两个已在 brand-text-v1 证明的酷比宝石显示常量碰撞，映射均一致为灵玉，未知碰撞会阻止构建。

proof.json 对两份完整惰性树复核：仅还原选中文字后与原树完全一致，co_code、字典键、功能 ID、类别、资源编号/路径、声音、属性、推荐列表、文件头、URL 以及所有未选字段均未改变；选中序列化范围外字节完全一致，按本地范围反向替换恢复精确原 SHA。原 PYC 与候选 PYC 仅在 ignored .artifacts，公开目录只含 JSON/Markdown。

同名 .py 只用标准库 tokenizer 划定原始 token，再由自有严格字面量语法读取赋值、整数、字符串、tuple/list 和有序字典对；未 ast/compile/eval/exec/import 原源码。原 GBK、引号/转义、注释、换行及所有未选字节逐字保留，完整源字面量树仅选中文字改变，可精确反向恢复。commodity 源原有 24 个重复键、每个出现 2 次且原值相同；不折叠字典，逐出现顺序完整保留，按 rowIndex 逐字段定位。

组合前置条件是 brand-text-v1 五文件均处于已主题化 after，包含 uiMain 的颜色+文字 SHA 132ffe6179118c04c74a78c128acad027853eb4c65704e8b3ce20b09faf66d38。默认 --client-root 只读校验；--apply/--restore 对本批 4 文件使用独立私有备份、绑定路径/计划的回执、独占操作锁、全量前检、每写前/后哈希、全量后检及可回滚写入。此前置五文件和 Client.exe 在事务中逐次复核，从不由本工具写入。发生竞争改动时停止，回滚仅覆盖当前仍等于本事务目标字节的本批文件，不覆盖外部新字节；这不能承诺排除不遵守锁的外部写入者在 OS 替换前极短窗口内竞争。

用带 Pillow 的自有 Python 或普通 Python 以 -B 调用 scripts/native-ui-catalog-brand.py：--build 生成候选和证明，--check 只读重放；--self-test 仅操作 .artifacts 内自有标记客户端与固定源数据副本。安装命令：--client-root <副本根目录>；添加 --apply 安装，--restore 恢复原 catalog，旧文字/颜色层保持要求。实际客户端由 root 操作，本次生成不安装。

边界：PYC 的 version 为 163，同目录源 .py 为 848；两种版本分别按各自原始数据改展示字段，未重编译、同步或删改目录内容。实际客户端优先加载何者、服务端名称覆盖、原生 DLL 逻辑、中文字体/长文布局、实际画面与用户验收均待验，因此本批不能证明整款 UI 完成。不是 269 条无条件全字符串替换。原程序、PYC、GUI 均未运行。

# 道家 Q 版美术阶段备份与接续

2026-11-28，America/New_York。此处保存本制作窗口已落盘的原生美术、在制母图、不可变出图请求、实际调用记录、逐图参考、导出器、独立回读及安装回执。整款游戏全部美术、全部 UI 的运行验收和手游交付仍未完成。

## 已安装基线

用户目录为 `C:\Users\luyua\Downloads\ABDM\Compressed\QQTang-Local\QQTang-Local\runtime\client-patched`。11月27日完成 3,054 资源、5,415 非空位置的可恢复安装和静态解码回读，详见 [实际安装回执](native-client-installation-20261127-cap-frame.json) 与 [隔离安装／重复／双回读／恢复检查](native-ui-install-fixture-20261127-cap-frame.json)。Client.exe 原字节未改；未执行客户端或原程序，运行与用户视觉验收保持 false。

当前统一包包括帽饰新增405件、脚下／背景装饰154件、背饰140件，以及此前的UI、库存、表情、部分世界帧和地图。统一包并不等于全部原生美术。

## 在制状态

- `bg-extra-v1`：389库存资源／388独立图像，17张母图与篮板单格修稿均已落盘，389原生文件已导出；尚未并入上述安装包。继续执行导出重放、独立回读和原生接触表检查，再合包、隔离安装测试和实际目录回读。
- `cladorn-extra-v1`：359独立身体装扮库存，15页固定请求。已返回01–06、09–12共10张原始母图；07/08旧调用没有可恢复结果，记录在该目录的 interrupted-generation-attempts 文件；13–15未返回成图。02需要真实修稿，按已选请求处理。不能将准备的359项计为已完成。
- `bomb-extra-v1`：271独立库存泡泡，12页源观察及请求已齐，尚无真实母图。02/03使用count-revision-01，锁定原资源81–87的一至七星数量。依 ready-generation-requests-20261127.json 的最终选择读取 `.input`。
- 人物完整连续动作、其余库存与佩戴世界状态、地图全态、怪物／特效、UI运行全态、音频与手游适配继续制作；旧回执和源路径总量不用于宣称整款完成百分比。

## 参考图与实际出图

每次生成／修图前实际打开所选图片，实际作为 `image_gen.imagegen` 图像输入；最多5张参考。图片本体与 `.generation.json`、不可变请求、submission、prompt、result 一起保存。宿主未披露实际 model／quality，记录保持 null。

当前用户指定邮件／组队参考已逐字节保存于 `references/image/current-20261127/`，各 `.source.json` 追溯F盘绝对路径。身体服饰参考保存于cladorn批的 `references/character-calligrapher-style.png`，追溯用户E盘原图。背景环境参考保存于bg批的 `style-reference-world-map.png`。历史实际用的旧参考版本原样保留，不倒填为新附件。

逐成图参考清单入口：

- [帽饰：所有26次真实返回、原生与派生图](../assets/native-client-ui/cap-extra-v1/REFERENCE_IMAGES.md)
- [脚下／背景装饰：154成图、接触表、拼图原图和F盘来源](../assets/native-client-ui/frame-extra-v1/reference-inputs.json)
- [背饰逐图实际参考](NATIVE_FPACK_EXTRA_REFERENCES_20261127.json)
- [背景逐图请求与参考](NATIVE_BG_EXTRA_20261127.md)
- [身体装扮逐页参考及拼图成员](../assets/native-client-ui/cladorn-extra-v1/REQUEST_REFERENCE_IMAGES.md)
- [泡泡逐页参考与最终请求](NATIVE_BOMB_EXTRA_20261127.md)

这些目录中的 source-decoded、source-contact 是原客户端静态类型／方向参考，不是自有成图；patch、decoded和母图由各清单区分。参考来源边界见 [QQ堂参照源](QQTANG_REFERENCE_SOURCE.md)。

## 校验和恢复

Python使用 `C:\Users\luyua\.codex\runtimes\agent-sprite-forge\Scripts\python.exe -B`。原始私有ZIP不提交，重放源合同需本机 `.artifacts/reference-inputs/QQTang-Local-v1.3.4.zip`，SHA256为 `fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7`；原pkg／idx和实际目录备份同样留在忽略目录。不得执行源EXE／DLL／PYC。冻结 `native-ui-format.py` 未改。

新增installer精确支持cladorn568：只读已知像素区，原68字节头和516字节未解释尾逐字节保留，按精确路径／原SHA／头SHA／尾SHA限制；完整容器语义与运行状态仍未知。5项后缀正反例、19项既有图像格式测试已通过。其他新批的检查结果按各独立回读报告记录；此阶段提交不宣称完整构建、远端CI或整款终验通过。

Git沿用项目普通二进制对象及 `* -text` 策略，无LFS跟踪文件，不迁移历史。此次先做正常本地checkpoint commit。当前唯一origin已通过GitHub仓库信息核实为public，连接器权限为pull=true、push=false；没有已核实获准且可写的私有备份远端，因此不向此公开远端推送本次阶段备份。后续正式发布与本地阶段保存分别据实记录，不改写历史、不强推。

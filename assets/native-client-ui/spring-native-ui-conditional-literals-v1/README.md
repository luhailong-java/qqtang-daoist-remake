# 原生界面八条条件路径复核

固定客户端的房间表情框默认隐藏。房间载入时用三位编号写入普通或会员表情，再开放表情格显示。婚礼确认框默认隐藏，婚礼模式装配时选用已有的中式或西式原创图。大厅引导底图初始占 1×1 像素，三个方向变体已装配。指南的变体切换，以及婚礼消息与模式装配先后顺序，仍待实机验收。

三条帮助贴图都属于 `enable=0` 的 `TTipDown` 原型，固定主界面代码中只有类定义。大厅房间时间图默认隐藏，常规 `updateRoom` 路径没有直接更新它。原生脚本之外的触发仍待实际对局核对。

`res/verify.bmp` 是验证流程生成的临时图。固定 `QQTModules.dll` 以 `wb` 写入带 `BM` 标记的文件，再通知 `ShowVerifyDlg` 读取。核验允许它缺席。存在时只将无重定向的散文件、有固定生产模块和完整 BMP 文件头的结果归为临时图，读取文件头即可。 [逐路径取证](route-evidence.json)

```powershell
python -B assets/native-client-ui/spring-native-ui-conditional-literals-v1/audit.py --check
```

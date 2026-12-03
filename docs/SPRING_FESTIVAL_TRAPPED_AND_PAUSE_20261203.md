# 春节困泡、暂停与赵云头像

2026-12-03 独立包增加 7 张运行图，共 211 个文件。 [困泡四人对照](../assets/characters/classics-independent-trapped-v1/preview.png) · [暂停两态](../assets/ui/spring-festival-pause-v1/scale-preview.png) · [赵云头像尺寸对照](../assets/characters/classics-profile-v1/zhao-yun/preview.png)

| 运行表面 | 接入内容 | 参考图 |
| --- | --- | --- |
| 对局困泡 | 关羽、林冲、孙悟空、赵云各有一张蹲缩入泡的春节姿态。角色身份和倒计时来自对局状态。四张共用 256×256 透明画幅，暖金云纹和朱红结衬托玉色泡壁。 | [母图与四张切片的逐图来源](../assets/characters/classics-independent-trapped-v1/REFERENCE_IMAGES.md) |
| 暂停弹窗 | 房主看到双竖条玉牌和继续按钮，队友看到沙漏等待牌。两张图使用同款八角玉牌、铜边和朱红结。 | [房主图与队友图的实际附件](../assets/ui/spring-festival-pause-v1/REFERENCE_IMAGES.md) |
| 赵云身份 | 512×512 专用透明头像接入登录和房间选角、顶部身份展示及对局名单。完整银盔、白缨和红枪轮廓用同一角色的项目原画核对。 | [赵云头像实际附件与用途](../assets/characters/classics-profile-v1/zhao-yun/REFERENCE_IMAGES.md) |

## 功能核验

独立包构建与 97 项自动测试通过。双玩家无界面浏览器检查使用 390×844 的房主与 1280×900 的队友。两端加载各自暂停图，服务端停表，续局后同步关闭弹窗。大厅加载赵云新头像。经典乱斗中赵云放出的糖泡触发困泡，两端 Canvas 均实际绘制新图并刷新倒计时，倒计时归零离场后停止绘制。这批新图的画风待用户验收。

下载目录的独立春节版快捷方式会构建并读取此批画稿。原生入口有自己的资源包和验收进度。 [独立包启动范围](INDEPENDENT_BUILD_SCOPE.md) · [QQ 堂参考说明](QQTANG_REFERENCE_SOURCE.md)

本批困泡为单张状态肖像，后续还有困入、晃动、解救和出泡表现。原创经典人物的完整跑步周期、受击与结算动作、其他角色四向、地图全态、装扮、特效、原生 UI、音频与手游实机仍在整款验收范围。整款终版待完成。 [整款清单与既有用户验收](SPRING_FESTIVAL_UI_20261130.md)

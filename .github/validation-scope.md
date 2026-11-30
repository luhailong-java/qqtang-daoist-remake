# 源码验证分支的固定范围

2026-11-30补充：经典人物接入增加`tests/native-classics-selection.test.py`，覆盖精确旧/新UI配对、源基线、归属分组和非Role插画不得伪称源Role绑定，共10项本地通过。检查只用自有合成记录，不需要原客户端ZIP或执行程序。工作流已接入该命令；本次尚未Push或运行新的远端CI，不将本地结果称为CI已通过。

2026-11-14补充：主验证工作流现在也由 `assets/**` 和 `references/**` 变更自动触发。原生美术、PNG规格、源数据合同及资源哈希均是现有检查的输入，不能只把脚本／测试文件列入触发条件。此次4053文件美术提交没有自动产生运行，手动dispatch又返回403，因此以小批工作流修正触发验证。GitHub的路径筛选对大型diff有文件数上限，范围外的素材排在前面时，脚本变更可能未进入参与筛选的文件集合；见[官方路径筛选说明](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#git-diff-comparisons)。实际原因仍以远端事件／运行结果为准。

以下10月小批范围是历史记录；本次主分支已发布的原生美术参与现有规格／哈希检查。19项本地图像格式测试包括两张真实私有源GIF回归，公开CI没有该ZIP时只跳过该一项，合成兼容位与篡改检查仍执行。CI通过不表示原客户端运行、用户视觉、全部UI或整款美术验收通过。

2026-10-28。此验证小批基于公开首批`6ea487b8b8fe316eff28f371f2e83d243eeab25b`，保留其已发布素材；只加入当前src/server、测试、列出的解析／导出工具与HTML。工作区正在制作的新增美术不纳入这次源码验证，不把部分源码检查称全部美术或整款游戏验收。

目标账号是用户已授权的luhailong-java，2026-10-28再次以现有本机Git凭据核对API账号ID300703237、public仓库及push权限；既有scope包含repo/workflow，没有新增登录或变更凭据。上传独立`codex/art-validation-20261028`分支，默认`codex/initial-public`保持原发布状态。固定提交／tree与逐文件输入SHA另存本机忽略的`.artifacts/remote-ci/`；不用切换工作分支或共享index捕捉在途美术。

检查使用GitHub标准`ubuntu-latest`托管运行器，仅公开仓库允许执行，contents权限只读；官方Actions以完整40位提交SHA固定，Node22、Python3.12、Pillow12.0.0。没有自托管运行器、缓存或产物上传。公开标准运行器适用[GitHub Actions计费说明](https://docs.github.com/en/billing/concepts/product-billing/github-actions)。本机资源协调继续有效，本轮测试／构建在远端执行。

预期检查为Node逻辑／服务端／源地图和新部件几何测试，DIMG严格解析／显式65537尾随段／metadata-only夹具、旧UI常量纯数据夹具、Python语法及基线素材打包。DIMG元数据测试明确不解RGBA；旧UI夹具不运行客户端字节码。实际结果以该提交对应的Actions日志为准，写入工作流本身不代表已通过。

此批不验证本机未上传的新PNG、完整地图几何、所有方向／动作、原版时序、挂点、所有页面状态、中文字号或各分辨率。源码通过后仍继续美术制作与独立运行验收。

## 命名与素材检查入口增量

2026-10-28后续增量以已通过的`53ddb843f4e275b378ea4623d3d79d4ebacc453e`为父提交，保存到独立`codex/linghu-brand-20261028`分支，沿用71项测试并增加JavaScript语法检查。游戏显示名改为《灵葫大作战》，仅额外纳入根已实际查看的`assets/branding/`字标及其来源记录、命名说明；其余在途美术仍不纳入此固定小批。新增检查类别的未上传候选会明确显示载入未完成，不能以源码构建成功推定这些资源已发布或验收。提交、输入哈希和实际运行结果另记，不预先标通过。

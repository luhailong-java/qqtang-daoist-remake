# 《灵葫大作战》换机交接

2026-12-03 制作暂停在迁移检查点。当前工作区 `E:/work/qqtang-daoist-remake`，开发分支 `codex/initial-public`，换机使用同名备份分支。对应私有 GitHub 项目为 [`luyuan-cpp/qqtang-daoist-art-backup`](https://github.com/luyuan-cpp/qqtang-daoist-art-backup)。本文件所在检查点以私有端该分支的完整 Git SHA 为准。上一笔独立版美术检查点为 `62384ed8abd5bba323b6d6af3a07117c8831e8d3`，此前用于上传的两个祖先断点为 `1accecfc9dc0764f1a938764084817ba330c6f90` 和 `6784861c000a5d362f96c98211970e70b28432bc`。本仓目前没有 Git 子模块。

## 已保存的成品与制作状态

- 你已确认关羽、林冲、孙悟空的造型方向，以及珍藏篮、玉环、桂灯童的 8 张修复帧画面。该批道具的挂点和原时序仍待验。 [用户确认记录](art-review-20261111/user-approval-20261112.json) · [三人配色与样貌确认](CHARACTER_DIRECTION_CLASSICS_20261129.md)
- 独立包共 228 个文件。关羽、林冲、孙悟空、赵云均有专用头像、四向站姿、四向两步跑姿和单张困泡图。登录、百灯会、房间、试穿、对战触控、音量和两种暂停等已接入春节画面。本轮迁移前的自动测试共 97 项。新角色和新界面画面的逐图验收仍待完成。 [整款交付账](SPRING_FESTIVAL_UI_20261130.md) · [跑姿](SPRING_FESTIVAL_STRIDE_PAIRS_20261203.md) · [困泡与暂停](SPRING_FESTIVAL_TRAPPED_AND_PAUSE_20261203.md)
- 原生目录最近回执记录 4,604 个静态路径和 6,965 张非空帧。登录后的全界面、动画姿态、设备实际显示仍待人工核对。独立版是单独启动的原创预览。 [原生覆盖](native-art-coverage-20261129.md) · [原生安装回执](native-client-installation-20261130-spring-dialog.json) · [独立版范围](INDEPENDENT_BUILD_SCOPE.md)
- v6 的两批画稿和生成回执分别在 `447c1260` 与 `f0487094`。它们属于另一路候选，后续应按实际界面审核接入。引用的两张上游图已有逐字节迁移副本。C 盘独有的两张早案已保全，等待接续人员评估其用途。 [v6 附图映射](../references/image/migration-20261203/README.md) · [C 盘早案与来源状态](../assets/migration-20261203/REFERENCE_IMAGES.md)

## 换机恢复与核验

新机先准备 Git、Git LFS 和 Node.js 22 或更新版本。以下命令在 E 盘 PowerShell 使用。私有仓库通过正常 GitHub 登录凭证访问。部署或预览只需 Git 中的运行素材。

```powershell
git clone --branch codex/initial-public --single-branch https://github.com/luyuan-cpp/qqtang-daoist-art-backup.git E:/work/qqtang-daoist-remake
Set-Location E:/work/qqtang-daoist-remake
git rev-parse HEAD
git lfs pull origin
git lfs ls-files --long HEAD
git submodule status
git fsck --connectivity-only --no-dangling
npm run build:independent
npm test
```

`git rev-parse HEAD` 应与迁移复核回报的完整 SHA 一致。检查点的 `git lfs ls-files --all` 为零条，项目图件以 Git 对象保留，上游 `image` 的 LFS 单独管理。将来清单列出资源时，从远端执行 `git lfs fetch --all origin` 后运行 `git lfs fsck --objects`，再用工作树实际二进制核对 SHA。复核应包含 228 个文件的独立包以及交接列出的迁移候选和参考图。

`npm run start:independent` 默认监听 `http://127.0.0.1:4388`。Windows 也可双击 `启动灵葫大作战.cmd`。以下两个功能检查使用 Chromium 和临时测试身份。Chrome 默认安装位置不同可设置当前进程的 `CHROME_BIN`。项目根目录运行，测试生成的浏览器临时数据留在已忽略的 `.artifacts`。

```powershell
node qa/festival-route-check.mjs
node qa/festival-trapped-check.mjs '/classics-independent-trapped-v1/zhao-yun.png' '/spring-festival-pause-v1/' '/classics-profile-v1/zhao-yun/portrait.png'
```

像素导出重放在 Python 3.14.3、Pillow 13.0.0、NumPy 2.5.4 验证。可在自己的虚拟环境安装同版依赖。本机旧 `.codex/runtimes/agent-sprite-forge` 路径只用于历史说明。

```powershell
py -3.14 -m venv E:/work/qqtang-tools
$artPython='E:/work/qqtang-tools/Scripts/python.exe'
& $artPython -m pip install 'Pillow==13.0.0' 'numpy==2.5.4'
& $artPython -B assets/characters/classics-independent-run-v1/prepare.py --check
& $artPython -B assets/characters/classics-independent-run-v1/prepare.py --alternate --check
& $artPython -B assets/characters/classics-independent-trapped-v1/prepare.py --check
& $artPython -B assets/ui/spring-festival-pause-v1/prepare.py --check
& $artPython -B assets/characters/classics-profile-v1/zhao-yun/prepare.py --verify
```

### 原生参考目录

旧机用的是 `C:/Users/luyua/Downloads/ABDM/Compressed/QQTang-Local/QQTang-Local`。独立春节版快捷方式指向本项目启动脚本，换机后可重新创建快捷方式。需要原生静态对照时，从固定的社区 QQTang-Local v1.3.4 ZIP 在独立目录恢复。文件为 288,298,460 字节，SHA-256 `fd9d80320605bebbe6c5d42fa182dfbe74486405fa3718093513b10969fabec7`。格式研究上游提交 `4b3a245fd985cabd4abd68ade6c282cc163d9edb`。 [固定下载和取证方法](QQTANG_REFERENCE_SOURCE.md) · [格式参考固定提交](../references/qqtang-map-data/README.md)

对新解包的 `runtime/client-patched` 路径，可先运行 `scripts/install-native-ui.py --client-root <新路径> --manifest assets/native-client-bundle/review-v1/manifest.json` 执行只读预检。需在测试副本应用时加 `--apply`，再使用 `scripts/verify-native-client-art.py` 加同样 `--client-root` 和 `--manifest` 执行静态回读。配色和文字分别见 `scripts/native-ui-color-data.py` 与 `scripts/native-ui-brand-data.py`，两者默认只读，变更测试副本才加 `--apply`。Windows 历史字体用于原生图件重放，现有导出保留在仓内。 [图层安装输入及恢复证据](native-ui-install-fixture-20261130-spring-dialog.json)

## 道家 Q 版参考与下一步

全部 UI 沿用道家 Q 版春节风格，明亮柔和日景、纸绢、哑金、玉色与克制朱砂，装饰避开文字和操作区。角色按项目设定采用《三国演义》《水浒传》《西游记》的原创设计，保留身份、服装和道具，可玩人物按实际状态补齐素材。优先用项目已采用的同类画稿作输入。每次生成或修改前打开匹配原图并实际传入，逐个成图记清实际路径、用途、拼图所含原图及回执。内置工具未返回模型或画质时，在记录中注明未披露。历史绝对路径保留为来源证据，换机使用相同哈希的仓内副本。 [现有生成配置](../config/image-generation.json)

| 用户指定参考 | 仓内同字节文件 | 用途 |
| --- | --- | --- |
| `F:/work/image/designs/mail-ui-v1/01-mail-event.png` | `references/image/current-20261127/01-mail-event.png` | 邮件、面板层级、颜色和材质 |
| `F:/work/image/designs/team-ui-v2/team-ui-v2.png` | `references/image/current-20261127/team-ui-v2.png` | 队伍、面板与控件 |
| `F:/work/image/designs/equipment-ui-20261009/tooltip-paper-source.png` | `assets/native-client-ui/profile-extra-v1/style-reference-tooltip-paper.png` | 提示框纸质材质 |
| `F:/work/image/designs/world-map-original-20260925/world-map-original.png` | `assets/ui/spring-festival-v1/references/world-map-original.png` | 地图画法与环境色 |
| `E:/work/image/Forge_道家卡牌美术_20261029_021828/references/art/character-calligrapher-style.png` | `assets/characters/classics-preview-v1/references/style-character-calligrapher.png` | 角色比例、线面与衣饰 |

`image` 上游基线 `15b3c1954b76ca7e2f8679d3a2499488009c3b63` 位于授权的 Azure Repos `https://luyuacpp.visualstudio.com/image/_git/image`。四张 F 盘图在上游受 LFS 管理，本仓的对应文件为完整 PNG，可用 `Get-FileHash -Algorithm SHA256` 复核。上游第三方参考克隆、客户端安装包、生成工具凭证、浏览器缓存和可重建构建包单独管理。新机若启用另一路 Image API，使用新机的授权工具与凭证环境，机器绑定的配置留在原机。

接续顺序以已有验收为基础。先补四位角色的跑步过渡、受击、困入、出泡与结算动作，核对锚点和道具遮挡。并行继续原生启动表面、动态 UI 和地图全态，逐项标有效状态和对应验收。之后补其他角色与地图、装扮与特效、原生音频及手游设备实测。用户目验按预览、待确认项和记录送审。整款美术仍在制作。

## 本机额外记录

`E:/work/qqtang-migration-20261203/` 另存 C 盘逐文件清单和其他窗口预先存在的 README 改动补丁。该改动继续留在原工作树，交接无需应用补丁。浏览器测试配置、原生安装回滚副本和旧构建可按需要另外管理。任何原文件的清理由总控统一核验后处理。

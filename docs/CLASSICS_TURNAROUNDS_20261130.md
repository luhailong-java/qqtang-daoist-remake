# 关羽、孙悟空：经典道家Q版四向身份参考

本批沿用用户已批准的三英雄样貌与共同道家Q画风，新增关羽、孙悟空的右/后/左/正四向完整人物。最终选择关羽v1和悟空v2；均1254×1254真正RGBA，严格2×2四等格，各4个完整人物及4件完整兵器；悟空每人一条完整猴尾。三国志11游戏专有美术不作参考。

本批真实调用builtin image_gen共3次；悟空v1因下排两格顶部仅7.815%/6.858%余量未达8%而保留FAIL，另外用真实图像编辑生成v2，未擦Alpha或靠bboxfit修补。选中关羽最小A≥8余量8.134%，悟空v2最小12.281%。原始返回、请求、实际submission/prompt/result和generation sidecar均保留，实际model/quality未披露记null。

| 人物 | 选中原图 | 原RGBA SHA256 |
|---|---|---|
| 关羽 | `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/turnaround-v1.png` | `8199a52807ab7719e6ddfe72c6a6745e41bf0e310fdff23098f20033a9f0bd38` |
| 孙悟空 | `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/sun-wukong/turnaround-v2.png` | `700ea425f02e75d69105fd59bf1c41085d6462ef475a271cb40d800b50b526ae` |

实际打开原始返回及明暗正常Alpha合成图后，关羽的绿巾、红润笑面、长黑须、金肩玉绿袍、玉葫芦及完整关刀保持；悟空的金毛金箍、猴脸耳、红巾虎裙、完整金箍棒与卷尾保持。背向均为真正后脑和后衣，不露前脸，左右方向明确。这是本次静态图观察，不等同用户逐派生验收、三维骨骼/左右生产方式或运行效果证明。

每格完整RGBA直接四等切保留（627×627），再拼回与原始1254图逐字节相同；没有逐向主体裁切、脚底对齐、A0外RGB抹除或native100尺寸变换。明暗图只是技术Alpha合成，无新增绘图。

## 保留的Alpha WARN

每板四格最外3px仍含Alpha1–7细微尾；以下数值是四个边缘矩形窗口的样本和，角落可以重叠计数，理想阈值0。A≥8边缘样本全部0。原始RGBA/完整切片均保留，没有擦除这些尾或把WARN写成全通过。

- `cell_outer3px_low_alpha1to7` 关羽 v1 cell0：value=165；thresholdIdeal=0；文件 `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/turnaround-v1.png`。
- `cell_outer3px_low_alpha1to7` 关羽 v1 cell1：value=167；thresholdIdeal=0；文件 `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/turnaround-v1.png`。
- `cell_outer3px_low_alpha1to7` 关羽 v1 cell2：value=63；thresholdIdeal=0；文件 `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/turnaround-v1.png`。
- `cell_outer3px_low_alpha1to7` 关羽 v1 cell3：value=284；thresholdIdeal=0；文件 `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/turnaround-v1.png`。
- `cell_outer3px_low_alpha1to7` 孙悟空 v2 cell0：value=1；thresholdIdeal=0；文件 `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/sun-wukong/turnaround-v2.png`。
- `cell_outer3px_low_alpha1to7` 孙悟空 v2 cell1：value=8；thresholdIdeal=0；文件 `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/sun-wukong/turnaround-v2.png`。
- `cell_outer3px_low_alpha1to7` 孙悟空 v2 cell2：value=51；thresholdIdeal=0；文件 `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/sun-wukong/turnaround-v2.png`。
- `cell_outer3px_low_alpha1to7` 孙悟空 v2 cell3：value=12；thresholdIdeal=0；文件 `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/sun-wukong/turnaround-v2.png`。

## 参考图

- 关羽：[逐成图实际参考绝对路径、用途及源拼图全部原图](../assets/characters/classics-turnarounds-v1/guan-yu/REFERENCE_IMAGES.md)。
- 孙悟空：[逐成图实际参考绝对路径、用途及源拼图全部原图](../assets/characters/classics-turnarounds-v1/sun-wukong/REFERENCE_IMAGES.md)。

首次各真实附4图：本人raw母版、已批三人板、同项目真实林冲四向图、对应源Role完整100画布组件拼图。悟空v2真实附3图：v1编辑目标、本人raw、已批三人板；未附Lin或source guide时不虚报为v2附件。

原Role1/3 source guide逐组件保留完整原生RGBA与offset，源四向实际查看为右/后/左/正。npack源为24帧/4方向，诊断选择每6帧块首代表；运行相位关系未证。该图仅帮助识别方向次序，不继承旧人外观、头身比或认定新人物已按100画布注册。冻结准备记录中的pending观测字段保留历史，实际查看结果另记各角色references/actual-source-direction-readback-20261130.json。

## 环境诊断

Forge doctor仅当前PATH/可选路由检查：0 FAIL、1 WARN、7 MISSING；不影响本批明确指定的builtin图片工具与PNG检查。实际使用固定Forge Python，不运行API/CLI付费后备，也不因可选视频/CLI缺失改换路线。完整诊断见机器记录。

- `python.path` WARN：other python.exe on PATH: C:/Python314/python.exe; ~/AppData/Local/Microsoft/WindowsApps/python.exe；记录文件 `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/doctor-20261130.json`。
- `ffmpeg` MISSING：ffmpeg is not on PATH; video decode and encode are unavailable (PNG-frame input still works)；记录文件 `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/doctor-20261130.json`。
- `media.api.openai` MISSING：OPENAI_API_KEY is not configured；记录文件 `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/doctor-20261130.json`。
- `media.api.gemini` MISSING：GOOGLE_API_KEY or GEMINI_API_KEY is not configured；记录文件 `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/doctor-20261130.json`。
- `media.api.xai` MISSING：XAI_API_KEY is not configured；记录文件 `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/doctor-20261130.json`。
- `media.api.byteplus` MISSING：ARK_API_KEY is not configured；记录文件 `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/doctor-20261130.json`。
- `media.api.fal` MISSING：FAL_KEY is not configured；记录文件 `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/doctor-20261130.json`。
- `cli.grok` MISSING：Grok Build CLI not found on PATH or in $GROK_HOME/bin；记录文件 `E:/work/qqtang-daoist-remake/assets/characters/classics-turnarounds-v1/guan-yu/doctor-20261130.json`。

原生分层、动作注册、脚底/头挂点、持续动画、时序、服装遮挡及客户端运行均未通过本图完成；native导出0，整款美术未完成。未修改旧母版/预览、旧Lin制作、UI、客户端、Git或聚合包。root另做恢复性checkpoint。


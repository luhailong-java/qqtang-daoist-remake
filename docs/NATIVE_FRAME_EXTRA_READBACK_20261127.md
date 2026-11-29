# frame154 原生库存候选冻结回检（2026-11-27）

154 个固定源资源、154 非空单帧、154 独立完整尺寸＋RGBA类，已导出154原生候选并完成只读重放、独立磁盘回读和七张原生接触表的实际查看。四叶修稿已选入；其他153件沿用原v1母图。

## 冻结结果

| 对象 | SHA-256 |
|---|---|
| manifest.json | `af976d2f9a47d8c886937c5ba26d21c255b771b6e664f478610eee41d7c0bfed` |
| 独立回读报告 | `841e58e311ad43c12044739ce5306648f01e9092d08e87c7eb90c1d611c357db` |
| 逐成图实际参考清单 | `8f0bceda42d7c21f4b18abdce28f0a1fadffa294257355b94966a9c1d0498b84` |
| 真实修稿选择 | `5db4b94659d7cb79aab78e1a567ef4f2d116322cf3cb3cfb1cc96884a1f76753` |

报告：[NATIVE_FRAME_EXTRA_READBACK_20261127.json](E:/work/qqtang-daoist-remake/docs/NATIVE_FRAME_EXTRA_READBACK_20261127.json)；逐成图实际参考清单：[reference-inputs.json](E:/work/qqtang-daoist-remake/assets/native-client-ui/frame-extra-v1/reference-inputs.json)。

## 已实际核验

- 154 个磁盘 DIMG 的原尺寸、mode、offset、完整结构和全部非pixel字节均保留；直接解码逐RGBA等于各自PNG。源及新图均154独立类，无类合并。
- 8 张真实母图＝7张原始母图＋1张最小真实编辑。仅class1／frame3由原三叶格替换为2红＋2金共四叶；原三叶格完整保留为unused。历史参考或旧排除库存的生成不计为本批新增调用。
- 155 个完整raw-ownership磁盘裁片可逐RGBA重拼全部8张母图，含1个未采用原格；616个实际归属边界带不含Alpha≥8。
- 每个完整选中格只增加24px真实Alpha0，原区域RGBA逐字节不变；独立重放全格仿射与native编码，逐字节等于磁盘pixel payload。
- Alpha≥8裁切0；低Alpha1..7重采样尾裁切117,513像素。原raw WARN191、低Alpha残色与所有完整原母图均保留，不键色、不蒙版、不删组件、不抬阈值。
- 1,335个证据链文件SHA引用通过；`scripts/build-native-frame-extra.py --check`和独立直接struct/Pillow回读均通过。
- 七张contact-native-light-dark-01..07.png已逐张实际打开，均含浅／深底及native1x／2x。四叶在原生尺寸可辨，花窗中心与实心小景分型保持。部分接触表标签较密，作为展示限制保留。

## 参考图（逐成图）

`reference-inputs.json.nativeImages`逐项列154张成图的实际输入绝对路径与用途；`deliveryContacts`逐张列七张交付接触表的实际输入。`referenceComposites`对每张源拼图列出全部原PNG绝对路径、SHA、class和原生路径。

实际用作图像输入的当前项目快照均在：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png`；颜色和金玉手绘材质，来源 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`，字节SHA `f1c1cb5cac9cab31aea470a01de0e8c5f5a353840f1c61d4b5dc14d41bd53413`。
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png`；面板控件及同套图标画法，来源 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`，字节SHA `bc2451d031e4c5bb30bdd80856587dcbbc12564f3bfda8706faa042958859e94`。

两份`.source.json`保存byte-identical复制记录。每个成图引用本次实际submission与所选不可变ref-revision请求，不把旧repo副本换称本次输入；旧六frame图仍为候选，未声称已获视觉验收。

### contact-native-light-dark-01.png

成图：[contact-native-light-dark-01.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/frame-extra-v1/contact-native-light-dark-01.png)。

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 界面颜色和金玉手绘材质。
  快照原图：`F:\work\image\designs\mail-ui-v1\01-mail-event.png`；来源记录：`E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png.source.json`。
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 界面面板控件及同套图标画法。
  快照原图：`F:\work\image\designs\team-ui-v2\team-ui-v2.png`；来源记录：`E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png.source.json`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\frame-extra-v1\source-contact-01.png` — 实际源物语义、数量、方向、轮廓；拼图所含原图见source.json。
  拼图所含24张原图已逐项列在referenceComposites该绝对路径下。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\frame-extra-v1\frame3-three-leaves-complete-raw-cell.png` — 已有原创frame3完整原RGBA格，修稿基底；保留现有三叶与细节。
  裁片原图：`E:\work\qqtang-daoist-remake\assets\native-client-ui\frame-extra-v1\mother-frame-01-v1.png`；完整矩形`[256, 0, 512, 256]`；生成记录及SHA均随清单保留。
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户当前邮件图的颜色与暖金手绘材质。
  快照原图：`F:\work\image\designs\mail-ui-v1\01-mail-event.png`；来源记录：`E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png.source.json`。
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户当前组队图的玉绿暖金象牙白与控件质感。
  快照原图：`F:\work\image\designs\team-ui-v2\team-ui-v2.png`；来源记录：`E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png.source.json`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\frame-extra-v1\source-decoded\class-001.png` — 原物四叶数量及形态语义，不复制原像素/Alpha/蓝色框。

### contact-native-light-dark-02.png

成图：[contact-native-light-dark-02.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/frame-extra-v1/contact-native-light-dark-02.png)。

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 界面颜色和金玉手绘材质。
  快照原图：`F:\work\image\designs\mail-ui-v1\01-mail-event.png`；来源记录：`E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png.source.json`。
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 界面面板控件及同套图标画法。
  快照原图：`F:\work\image\designs\team-ui-v2\team-ui-v2.png`；来源记录：`E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png.source.json`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\frame-extra-v1\source-contact-02.png` — 实际源物语义、数量、方向、轮廓；拼图所含原图见source.json。
  拼图所含24张原图已逐项列在referenceComposites该绝对路径下。

### contact-native-light-dark-03.png

成图：[contact-native-light-dark-03.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/frame-extra-v1/contact-native-light-dark-03.png)。

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 界面颜色和金玉手绘材质。
  快照原图：`F:\work\image\designs\mail-ui-v1\01-mail-event.png`；来源记录：`E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png.source.json`。
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 界面面板控件及同套图标画法。
  快照原图：`F:\work\image\designs\team-ui-v2\team-ui-v2.png`；来源记录：`E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png.source.json`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\frame-extra-v1\source-contact-03.png` — 实际源物语义、数量、方向、轮廓；拼图所含原图见source.json。
  拼图所含24张原图已逐项列在referenceComposites该绝对路径下。

### contact-native-light-dark-04.png

成图：[contact-native-light-dark-04.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/frame-extra-v1/contact-native-light-dark-04.png)。

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 界面颜色和金玉手绘材质。
  快照原图：`F:\work\image\designs\mail-ui-v1\01-mail-event.png`；来源记录：`E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png.source.json`。
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 界面面板控件及同套图标画法。
  快照原图：`F:\work\image\designs\team-ui-v2\team-ui-v2.png`；来源记录：`E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png.source.json`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\frame-extra-v1\source-contact-04.png` — 实际源物语义、数量、方向、轮廓；拼图所含原图见source.json。
  拼图所含24张原图已逐项列在referenceComposites该绝对路径下。

### contact-native-light-dark-05.png

成图：[contact-native-light-dark-05.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/frame-extra-v1/contact-native-light-dark-05.png)。

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 界面颜色和金玉手绘材质。
  快照原图：`F:\work\image\designs\mail-ui-v1\01-mail-event.png`；来源记录：`E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png.source.json`。
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 界面面板控件及同套图标画法。
  快照原图：`F:\work\image\designs\team-ui-v2\team-ui-v2.png`；来源记录：`E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png.source.json`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\frame-extra-v1\source-contact-05.png` — 实际源物语义、数量、方向、轮廓；拼图所含原图见source.json。
  拼图所含24张原图已逐项列在referenceComposites该绝对路径下。

### contact-native-light-dark-06.png

成图：[contact-native-light-dark-06.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/frame-extra-v1/contact-native-light-dark-06.png)。

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 界面颜色和金玉手绘材质。
  快照原图：`F:\work\image\designs\mail-ui-v1\01-mail-event.png`；来源记录：`E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png.source.json`。
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 界面面板控件及同套图标画法。
  快照原图：`F:\work\image\designs\team-ui-v2\team-ui-v2.png`；来源记录：`E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png.source.json`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\frame-extra-v1\source-contact-06.png` — 实际源物语义、数量、方向、轮廓；拼图所含原图见source.json。
  拼图所含24张原图已逐项列在referenceComposites该绝对路径下。

### contact-native-light-dark-07.png

成图：[contact-native-light-dark-07.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/frame-extra-v1/contact-native-light-dark-07.png)。

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 界面颜色和金玉手绘材质。
  快照原图：`F:\work\image\designs\mail-ui-v1\01-mail-event.png`；来源记录：`E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png.source.json`。
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 界面面板控件及同套图标画法。
  快照原图：`F:\work\image\designs\team-ui-v2\team-ui-v2.png`；来源记录：`E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png.source.json`。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\frame-extra-v1\source-contact-07.png` — 实际源物语义、数量、方向、轮廓；拼图所含原图见source.json。
  拼图所含10张原图已逐项列在referenceComposites该绝对路径下。

## 状态与范围

这是库存图批次，与旧六件合计160条frame库存路径。源frame类别包含角色背景、脚下装饰、花窗和实心小景；本批没有把它们统画成头像框。库存路径数不能计为世界动画、挂点或整款游戏完成。用户视觉验收、原时序和实际客户端运行仍未验证。

本子任务未操作Git、bundle或实际client，未执行原EXE、DLL、PYC或GUI。原archive/program未被复制进本批交付。

## 只读复查

```powershell
& 'C:\Users\luyua\.codex\runtimes\agent-sprite-forge\Scripts\python.exe' -B scripts/build-native-frame-extra.py --check
& 'C:\Users\luyua\.codex\runtimes\agent-sprite-forge\Scripts\python.exe' -B scripts/verify-native-frame-extra-readback.py --manifest-sha256 af976d2f9a47d8c886937c5ba26d21c255b771b6e664f478610eee41d7c0bfed
```

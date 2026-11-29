# 道家Q版背景库存候选准备

固定QQTang-Local v1.3.4 ZIP源bg395条，排除旧bg1/2/3/4/7/12后389资源、389非空单帧、388独立完整RGBA。bg254与255是原尺寸及完整RGBA真别名；两者商品名分别为婚礼右/左，库存图不推断世界朝向和挂点。
全为loose；实际object.idx解析没有包内镜像。mode3共360，mode8共29，112个位置本体全不透明。尺寸373张56×53、10张52×63、3张52×65、2张66×66、1张56×50。
catalog848 PY两表各覆盖389；163 PYC仅item140/commodity137，明确用category+resourceNumber tuple绑定，未执行源码/PYC或任何客户端程序。
bg不全是山水，包含纸笺、纪念牌、角色肖像与器物等；逐张实际查看源接触表后设计新的道家Q版画法，不把未看的源图仅凭名称猜画。旧6件仍候选，不称已验收。
源接触表实际查看页：[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17]；准备请求17/17；实际原生导出389/389。
完整母图/完整矩形RGBA归属保留并重拼核对；真实3px归属带不得含Alpha≥8，24px留白/48px走廊不足仍WARN；只加24px实际Alpha0，不键色、不擦低Alpha、不借原Alpha蒙皮。原native尺寸/mode/offset及全部非pixel字节保留。
库存静帧不等于世界背景动画、原时序、挂点或实际客户端；这些及用户视觉、整款美术完成均未验。

## 参考图

每次实际生成前，root须打开所选请求input内四张真实输入；下列清单按成图目标列出绝对路径、用途及拼图原图。原F盘参考经字节不变拷贝，原绝对路径与SHA保存在source.json。

本批实际导出 389 路径；来源独立RGBA 388，原生独立RGBA以manifest核验值为准。已返回真实图像的IG（含真修稿）18 次；raw留白/走廊等WARN 903 项均保留。
原生Alpha≥8裁切 0；Alpha1–7重采样尾部裁切 128174，按每个原生位置计数；全母图和完整RGBA格未擦除。
实际参考输入、各母图/修稿/原native/decoded/完整raw格/pad格和交付接触表逐图清单：`assets/native-client-ui/bg-extra-v1/reference-inputs.json`。用户视觉与客户端运行验收仍false。

### assets/native-client-ui/bg-extra-v1/mother-bg-01-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-01.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-000.png`（bg5）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-001.png`（bg6）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-002.png`（bg8）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-003.png`（bg9）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-004.png`（bg10）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-005.png`（bg11）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-006.png`（bg13）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-007.png`（bg14）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-008.png`（bg15）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-009.png`（bg16）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-010.png`（bg17）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-011.png`（bg29）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-012.png`（bg30）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-013.png`（bg31）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-014.png`（bg32）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-015.png`（bg33）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-016.png`（bg34）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-017.png`（bg35）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-018.png`（bg36）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-019.png`（bg37）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-020.png`（bg38）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-021.png`（bg39）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-022.png`（bg40）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-023.png`（bg41）

### assets/native-client-ui/bg-extra-v1/mother-bg-02-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-02.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-024.png`（bg42）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-025.png`（bg43）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-026.png`（bg44）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-027.png`（bg45）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-028.png`（bg46）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-029.png`（bg47）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-030.png`（bg48）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-031.png`（bg49）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-032.png`（bg50）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-033.png`（bg51）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-034.png`（bg52）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-035.png`（bg53）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-036.png`（bg54）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-037.png`（bg55）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-038.png`（bg56）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-039.png`（bg57）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-040.png`（bg58）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-041.png`（bg59）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-042.png`（bg60）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-043.png`（bg61）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-044.png`（bg62）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-045.png`（bg63）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-046.png`（bg64）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-047.png`（bg65）

### assets/native-client-ui/bg-extra-v1/mother-bg-03-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-03.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-048.png`（bg66）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-049.png`（bg67）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-050.png`（bg68）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-051.png`（bg69）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-052.png`（bg70）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-053.png`（bg71）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-054.png`（bg72）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-055.png`（bg73）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-056.png`（bg88）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-057.png`（bg89）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-058.png`（bg91）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-059.png`（bg93）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-060.png`（bg94）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-061.png`（bg95）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-062.png`（bg96）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-063.png`（bg97）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-064.png`（bg98）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-065.png`（bg99）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-066.png`（bg100）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-067.png`（bg101）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-068.png`（bg102）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-069.png`（bg104）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-070.png`（bg108）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-071.png`（bg109）

### assets/native-client-ui/bg-extra-v1/mother-bg-04-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-04.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-072.png`（bg110）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-073.png`（bg111）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-074.png`（bg112）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-075.png`（bg113）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-076.png`（bg128）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-077.png`（bg129）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-078.png`（bg130）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-079.png`（bg131）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-080.png`（bg132）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-081.png`（bg133）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-082.png`（bg134）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-083.png`（bg135）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-084.png`（bg136）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-085.png`（bg137）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-086.png`（bg138）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-087.png`（bg139）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-088.png`（bg140）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-089.png`（bg141）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-090.png`（bg142）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-091.png`（bg143）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-092.png`（bg144）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-093.png`（bg145）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-094.png`（bg146）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-095.png`（bg149）

### assets/native-client-ui/bg-extra-v1/mother-bg-05-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-05.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-096.png`（bg150）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-097.png`（bg151）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-098.png`（bg152）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-099.png`（bg156）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-100.png`（bg159）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-101.png`（bg160）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-102.png`（bg161）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-103.png`（bg162）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-104.png`（bg163）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-105.png`（bg164）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-106.png`（bg166）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-107.png`（bg167）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-108.png`（bg168）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-109.png`（bg169）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-110.png`（bg172）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-111.png`（bg173）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-112.png`（bg177）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-113.png`（bg178）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-114.png`（bg181）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-115.png`（bg182）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-116.png`（bg183）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-117.png`（bg184）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-118.png`（bg185）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-119.png`（bg191）

### assets/native-client-ui/bg-extra-v1/mother-bg-06-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-06.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-120.png`（bg192）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-121.png`（bg193）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-122.png`（bg194）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-123.png`（bg197）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-124.png`（bg198）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-125.png`（bg199）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-126.png`（bg200）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-127.png`（bg201）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-128.png`（bg202）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-129.png`（bg203）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-130.png`（bg225）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-131.png`（bg226）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-132.png`（bg227）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-133.png`（bg228）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-134.png`（bg229）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-135.png`（bg230）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-136.png`（bg231）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-137.png`（bg232）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-138.png`（bg233）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-139.png`（bg234）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-140.png`（bg236）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-141.png`（bg237）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-142.png`（bg238）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-143.png`（bg239）

### assets/native-client-ui/bg-extra-v1/mother-bg-07-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-07.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-144.png`（bg240）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-145.png`（bg241）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-146.png`（bg242）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-147.png`（bg243）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-148.png`（bg244）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-149.png`（bg245）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-150.png`（bg246）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-151.png`（bg247）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-152.png`（bg248）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-153.png`（bg249）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-154.png`（bg250）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-155.png`（bg251）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-156.png`（bg252）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-157.png`（bg253）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-158.png`（bg254）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-159.png`（bg256）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-160.png`（bg257）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-161.png`（bg258）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-162.png`（bg259）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-163.png`（bg260）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-164.png`（bg261）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-165.png`（bg262）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-166.png`（bg263）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-167.png`（bg264）

### assets/native-client-ui/bg-extra-v1/mother-bg-08-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-08.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-168.png`（bg265）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-169.png`（bg266）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-170.png`（bg267）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-171.png`（bg268）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-172.png`（bg269）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-173.png`（bg270）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-174.png`（bg271）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-175.png`（bg272）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-176.png`（bg274）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-177.png`（bg275）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-178.png`（bg276）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-179.png`（bg277）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-180.png`（bg278）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-181.png`（bg279）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-182.png`（bg280）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-183.png`（bg281）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-184.png`（bg282）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-185.png`（bg283）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-186.png`（bg284）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-187.png`（bg285）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-188.png`（bg286）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-189.png`（bg287）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-190.png`（bg288）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-191.png`（bg289）

### assets/native-client-ui/bg-extra-v1/mother-bg-09-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-09.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-192.png`（bg290）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-193.png`（bg291）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-194.png`（bg292）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-195.png`（bg293）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-196.png`（bg294）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-197.png`（bg295）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-198.png`（bg296）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-199.png`（bg297）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-200.png`（bg298）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-201.png`（bg299）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-202.png`（bg300）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-203.png`（bg301）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-204.png`（bg302）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-205.png`（bg303）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-206.png`（bg304）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-207.png`（bg305）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-208.png`（bg306）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-209.png`（bg307）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-210.png`（bg308）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-211.png`（bg309）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-212.png`（bg310）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-213.png`（bg311）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-214.png`（bg312）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-215.png`（bg313）

### assets/native-client-ui/bg-extra-v1/mother-bg-10-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-10.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-216.png`（bg314）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-217.png`（bg315）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-218.png`（bg316）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-219.png`（bg317）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-220.png`（bg318）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-221.png`（bg319）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-222.png`（bg320）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-223.png`（bg321）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-224.png`（bg322）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-225.png`（bg324）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-226.png`（bg325）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-227.png`（bg326）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-228.png`（bg327）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-229.png`（bg328）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-230.png`（bg330）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-231.png`（bg331）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-232.png`（bg333）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-233.png`（bg334）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-234.png`（bg335）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-235.png`（bg336）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-236.png`（bg337）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-237.png`（bg338）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-238.png`（bg339）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-239.png`（bg340）

### assets/native-client-ui/bg-extra-v1/mother-bg-11-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-11.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-240.png`（bg341）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-241.png`（bg342）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-242.png`（bg343）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-243.png`（bg350）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-244.png`（bg351）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-245.png`（bg352）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-246.png`（bg353）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-247.png`（bg354）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-248.png`（bg355）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-249.png`（bg356）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-250.png`（bg357）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-251.png`（bg358）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-252.png`（bg360）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-253.png`（bg362）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-254.png`（bg363）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-255.png`（bg364）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-256.png`（bg365）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-257.png`（bg366）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-258.png`（bg367）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-259.png`（bg368）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-260.png`（bg369）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-261.png`（bg370）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-262.png`（bg371）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-263.png`（bg372）

### assets/native-client-ui/bg-extra-v1/mother-bg-12-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-12.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-264.png`（bg374）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-265.png`（bg375）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-266.png`（bg376）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-267.png`（bg380）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-268.png`（bg381）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-269.png`（bg382）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-270.png`（bg385）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-271.png`（bg393）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-272.png`（bg400）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-273.png`（bg401）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-274.png`（bg403）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-275.png`（bg404）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-276.png`（bg405）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-277.png`（bg407）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-278.png`（bg408）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-279.png`（bg450）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-280.png`（bg451）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-281.png`（bg457）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-282.png`（bg458）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-283.png`（bg459）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-284.png`（bg460）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-285.png`（bg461）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-286.png`（bg462）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-287.png`（bg463）

### assets/native-client-ui/bg-extra-v1/mother-bg-13-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-13.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-288.png`（bg465）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-289.png`（bg466）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-290.png`（bg467）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-291.png`（bg468）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-292.png`（bg469）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-293.png`（bg470）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-294.png`（bg471）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-295.png`（bg472）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-296.png`（bg473）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-297.png`（bg474）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-298.png`（bg475）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-299.png`（bg476）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-300.png`（bg477）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-301.png`（bg478）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-302.png`（bg479）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-303.png`（bg480）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-304.png`（bg481）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-305.png`（bg482）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-306.png`（bg483）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-307.png`（bg484）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-308.png`（bg485）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-309.png`（bg486）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-310.png`（bg487）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-311.png`（bg488）

### assets/native-client-ui/bg-extra-v1/mother-bg-14-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-14.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-312.png`（bg489）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-313.png`（bg490）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-314.png`（bg491）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-315.png`（bg492）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-316.png`（bg493）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-317.png`（bg494）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-318.png`（bg495）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-319.png`（bg496）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-320.png`（bg498）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-321.png`（bg499）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-322.png`（bg500）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-323.png`（bg501）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-324.png`（bg502）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-325.png`（bg503）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-326.png`（bg504）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-327.png`（bg505）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-328.png`（bg506）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-329.png`（bg507）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-330.png`（bg508）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-331.png`（bg509）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-332.png`（bg510）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-333.png`（bg511）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-334.png`（bg512）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-335.png`（bg513）

### assets/native-client-ui/bg-extra-v1/mother-bg-15-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-15.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-336.png`（bg514）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-337.png`（bg515）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-338.png`（bg516）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-339.png`（bg517）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-340.png`（bg518）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-341.png`（bg519）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-342.png`（bg520）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-343.png`（bg521）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-344.png`（bg522）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-345.png`（bg523）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-346.png`（bg524）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-347.png`（bg525）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-348.png`（bg527）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-349.png`（bg528）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-350.png`（bg529）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-351.png`（bg530）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-352.png`（bg531）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-353.png`（bg532）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-354.png`（bg533）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-355.png`（bg534）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-356.png`（bg535）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-357.png`（bg536）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-358.png`（bg538）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-359.png`（bg539）

### assets/native-client-ui/bg-extra-v1/mother-bg-16-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-16.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-360.png`（bg540）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-361.png`（bg541）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-362.png`（bg542）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-363.png`（bg543）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-364.png`（bg544）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-365.png`（bg545）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-366.png`（bg546）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-367.png`（bg547）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-368.png`（bg548）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-369.png`（bg549）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-370.png`（bg550）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-371.png`（bg551）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-372.png`（bg552）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-373.png`（bg553）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-374.png`（bg554）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-375.png`（bg555）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-376.png`（bg556）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-377.png`（bg557）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-378.png`（bg558）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-379.png`（bg559）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-380.png`（bg560）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-381.png`（bg561）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-382.png`（bg562）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-383.png`（bg563）

### assets/native-client-ui/bg-extra-v1/mother-bg-17-v1.png

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-17.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- 拼图所含原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-384.png`（bg564）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-385.png`（bg565）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-386.png`（bg566）
  - `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-387.png`（bg567）


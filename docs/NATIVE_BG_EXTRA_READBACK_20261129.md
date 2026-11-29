# 库存背景 bg-extra-v1：2026-11-29 独立回读与静态复核

本批冻结 manifest：`d5bcc7339f226e192a54b41b3105bc9df89022d87083cadd5c4d079108ad9e4a`。389 个库存背景资源位置、388 类独立 RGBA；原 bg254/bg255 的真实别名保持。本记录仅覆盖库存背景静态图，不表示整款美术、地图全态、挂点、原时序或客户端终验完成。

完整 JSON：[NATIVE_BG_EXTRA_READBACK_20261129.json](E:/work/qqtang-daoist-remake/docs/NATIVE_BG_EXTRA_READBACK_20261129.json)。

| 检查 | 实际结果 |
|---|---|
| 独立 struct/Pillow 源和 native 回读 | 389 位置；388 源类与 388 native 类；1 个别名 |
| 原生帧结构与非像素字节 | 保持 |
| 全母图完整 RGBA 重组 | 18 张全部一致，包括未选原格 |
| 24px 新增实际 Alpha=0 四边 | 1556 条检查通过 |
| A>=8 像素裁切 | 0 |
| A1..7 重采样尾像素超出 native | 128174；原母图、完整格保留 |
| 原始名义格线/间距警告 | 903 条保留；完整实际 ownership 以同一 A>=8 阈值检查 |
| --check 只读回放 | exit 0；4098 文件 SHA/大小/mtime 与全集不变 |
| 逐图参考独立审计 | 35177 次引用检查、3694 唯一文件；389 native / 17 接触表 / 388 源类拼图成员 |
| 实际静态打开 | 17 页 native 浅/深底，原尺寸 1x 与 nearest 2x；另看修稿母图、修稿前完整格及原客户端 class249 |
| 用户视觉验收 / native 运行 | 均未宣称通过 |

## 回读命令

```powershell
C:\Users\luyua\.codex\runtimes\agent-sprite-forge\Scripts\python.exe -B scripts/build-native-bg-extra.py --check
C:\Users\luyua\.codex\runtimes\agent-sprite-forge\Scripts\python.exe -B scripts/build-native-bg-extra.py --independent-check --manifest-sha256 d5bcc7339f226e192a54b41b3105bc9df89022d87083cadd5c4d079108ad9e4a --verified-on 2026-11-29
```

本次为真实 2026-11-29 回读。20261127 生成请求、actual submission、原图、真实返回及失败请求保留历史日期；没有补造 20261128 回读。验证器增加显式 `--verified-on`，因此重建 manifest 以钉住新脚本 SHA；原生输出未重新生成美术。

## 证据文件

- [独立回读](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/native-independent-readback-20261129.json) — SHA256 `7306eceaa8d7c1d5d2b24c53229d0d805dcec177c5781f0ec5ffa948ae1cbdad`
- [只读回放收据](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/readonly-replay-receipt-20261129.json) — SHA256 `6ba7e3de992ec54984b71923e940f4e6beb12c3e781fae4caaae315d1977bec3`
- [实际静态打开记录](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/native-contact-review-20261129.json) — SHA256 `56fb311d9722e2b5cd046f9b22b5be3ea89b55f09696706cf497f04fca062f2d`
- [独立参考审计](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/reference-independent-audit-20261129.json) — SHA256 `2ee2bd80e2446b866d75fcc8360dcf1308da4ec5b6761e86641dbbcf3ebbd1d5`
- [逐张成图实际参考输入与原图成员](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/reference-inputs.json) — SHA256 `2def4f803b33453405da4b1d90d1e87c709ad4f66df8b2fd57c354be547844d7`
- [source contract](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/source-contract.json) — SHA256 `a329b6d1b6fb907d12360067427fde91d8e0e5894d1ede5923f262a7b6044fcd`

## bg356 / class249 的最小修稿

原客户端源图是高架篮球架与球场。原生成格错误画成月门，完整待修格作为实际第一个图像输入；另外四张输入为当前邮件、组队、世界地图快照及 source-contact-11。真实 fix02 返回图已实际打开：右上完整长方篮板、前伸水平篮筐与短网、单立杆、球场线、球和两旗均在。native 第 11 页也能读到篮板和篮筐。

原 fix01 因 6 张参考超过 5 张上限被工具验证拒绝，没有生成图像；不计入 18 次真实成功生成。17 张原母图、1 张真实最小修稿、原失败请求及拒绝结果均保留。

## 本次接触表逐张参考图

以下每张接触表列出实际图像输入的绝对路径与用途。所有 389 张 decoded/native 的逐图对应及其完整 raw/pad 格记录见上方 reference-inputs.json 的 nativeImages；每张源拼图所含的全部原图列在下方。接触表合成本身没有调用图像模型。

### 第 01 页

成图：[contact-native-light-dark-01.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-01.png)；资源编号：5, 6, 8, 9, 10, 11, 13, 14, 15, 16, 17, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41。

bg5–41: palace stairs, pond, orchard, furnace, gates, group boards and individual scene motifs remain readable in both native scales.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-01.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-000.png` — 原客户端 class0 / bg5 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-001.png` — 原客户端 class1 / bg6 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-002.png` — 原客户端 class2 / bg8 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-003.png` — 原客户端 class3 / bg9 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-004.png` — 原客户端 class4 / bg10 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-005.png` — 原客户端 class5 / bg11 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-006.png` — 原客户端 class6 / bg13 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-007.png` — 原客户端 class7 / bg14 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-008.png` — 原客户端 class8 / bg15 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-009.png` — 原客户端 class9 / bg16 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-010.png` — 原客户端 class10 / bg17 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-011.png` — 原客户端 class11 / bg29 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-012.png` — 原客户端 class12 / bg30 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-013.png` — 原客户端 class13 / bg31 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-014.png` — 原客户端 class14 / bg32 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-015.png` — 原客户端 class15 / bg33 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-016.png` — 原客户端 class16 / bg34 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-017.png` — 原客户端 class17 / bg35 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-018.png` — 原客户端 class18 / bg36 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-019.png` — 原客户端 class19 / bg37 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-020.png` — 原客户端 class20 / bg38 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-021.png` — 原客户端 class21 / bg39 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-022.png` — 原客户端 class22 / bg40 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-023.png` — 原客户端 class23 / bg41 的完整静态语义证据；仅供参照。

### 第 02 页

成图：[contact-native-light-dark-02.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-02.png)；资源编号：42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65。

bg42–65: teacher and child portrait cards, fountain and town scenes retain their distinct silhouettes and small-scene purposes.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-02.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-024.png` — 原客户端 class24 / bg42 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-025.png` — 原客户端 class25 / bg43 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-026.png` — 原客户端 class26 / bg44 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-027.png` — 原客户端 class27 / bg45 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-028.png` — 原客户端 class28 / bg46 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-029.png` — 原客户端 class29 / bg47 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-030.png` — 原客户端 class30 / bg48 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-031.png` — 原客户端 class31 / bg49 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-032.png` — 原客户端 class32 / bg50 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-033.png` — 原客户端 class33 / bg51 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-034.png` — 原客户端 class34 / bg52 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-035.png` — 原客户端 class35 / bg53 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-036.png` — 原客户端 class36 / bg54 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-037.png` — 原客户端 class37 / bg55 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-038.png` — 原客户端 class38 / bg56 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-039.png` — 原客户端 class39 / bg57 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-040.png` — 原客户端 class40 / bg58 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-041.png` — 原客户端 class41 / bg59 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-042.png` — 原客户端 class42 / bg60 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-043.png` — 原客户端 class43 / bg61 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-044.png` — 原客户端 class44 / bg62 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-045.png` — 原客户端 class45 / bg63 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-046.png` — 原客户端 class46 / bg64 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-047.png` — 原客户端 class47 / bg65 的完整静态语义证据；仅供参照。

### 第 03 页

成图：[contact-native-light-dark-03.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-03.png)；资源编号：66, 67, 68, 69, 70, 71, 72, 73, 88, 89, 91, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 104, 108, 109。

bg66–110: courtyard, clouds, sunset, leaf, armour, cabinets, paired children, windows and flowers remain distinct.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-03.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-048.png` — 原客户端 class48 / bg66 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-049.png` — 原客户端 class49 / bg67 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-050.png` — 原客户端 class50 / bg68 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-051.png` — 原客户端 class51 / bg69 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-052.png` — 原客户端 class52 / bg70 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-053.png` — 原客户端 class53 / bg71 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-054.png` — 原客户端 class54 / bg72 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-055.png` — 原客户端 class55 / bg73 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-056.png` — 原客户端 class56 / bg88 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-057.png` — 原客户端 class57 / bg89 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-058.png` — 原客户端 class58 / bg91 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-059.png` — 原客户端 class59 / bg93 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-060.png` — 原客户端 class60 / bg94 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-061.png` — 原客户端 class61 / bg95 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-062.png` — 原客户端 class62 / bg96 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-063.png` — 原客户端 class63 / bg97 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-064.png` — 原客户端 class64 / bg98 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-065.png` — 原客户端 class65 / bg99 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-066.png` — 原客户端 class66 / bg100 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-067.png` — 原客户端 class67 / bg101 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-068.png` — 原客户端 class68 / bg102 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-069.png` — 原客户端 class69 / bg104 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-070.png` — 原客户端 class70 / bg108 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-071.png` — 原客户端 class71 / bg109 的完整静态语义证据；仅供参照。

### 第 04 页

成图：[contact-native-light-dark-04.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-04.png)；资源编号：110, 111, 112, 113, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 149。

bg111–148: Q portraits, ribbons, star map, lamps, gourd emblem, dragon, knots, paired figures and books remain distinguishable.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-04.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-072.png` — 原客户端 class72 / bg110 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-073.png` — 原客户端 class73 / bg111 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-074.png` — 原客户端 class74 / bg112 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-075.png` — 原客户端 class75 / bg113 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-076.png` — 原客户端 class76 / bg128 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-077.png` — 原客户端 class77 / bg129 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-078.png` — 原客户端 class78 / bg130 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-079.png` — 原客户端 class79 / bg131 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-080.png` — 原客户端 class80 / bg132 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-081.png` — 原客户端 class81 / bg133 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-082.png` — 原客户端 class82 / bg134 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-083.png` — 原客户端 class83 / bg135 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-084.png` — 原客户端 class84 / bg136 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-085.png` — 原客户端 class85 / bg137 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-086.png` — 原客户端 class86 / bg138 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-087.png` — 原客户端 class87 / bg139 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-088.png` — 原客户端 class88 / bg140 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-089.png` — 原客户端 class89 / bg141 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-090.png` — 原客户端 class90 / bg142 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-091.png` — 原客户端 class91 / bg143 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-092.png` — 原客户端 class92 / bg144 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-093.png` — 原客户端 class93 / bg145 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-094.png` — 原客户端 class94 / bg146 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-095.png` — 原客户端 class95 / bg149 的完整静态语义证据；仅供参照。

### 第 05 页

成图：[contact-native-light-dark-05.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-05.png)；资源编号：150, 151, 152, 156, 159, 160, 161, 162, 163, 164, 166, 167, 168, 169, 172, 173, 177, 178, 181, 182, 183, 184, 185, 191。

bg149–190: chambers, crane and moon, reliefs, altar, pig mascot, child group and winter town read as cohesive own designs.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-05.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-096.png` — 原客户端 class96 / bg150 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-097.png` — 原客户端 class97 / bg151 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-098.png` — 原客户端 class98 / bg152 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-099.png` — 原客户端 class99 / bg156 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-100.png` — 原客户端 class100 / bg159 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-101.png` — 原客户端 class101 / bg160 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-102.png` — 原客户端 class102 / bg161 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-103.png` — 原客户端 class103 / bg162 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-104.png` — 原客户端 class104 / bg163 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-105.png` — 原客户端 class105 / bg164 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-106.png` — 原客户端 class106 / bg166 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-107.png` — 原客户端 class107 / bg167 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-108.png` — 原客户端 class108 / bg168 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-109.png` — 原客户端 class109 / bg169 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-110.png` — 原客户端 class110 / bg172 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-111.png` — 原客户端 class111 / bg173 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-112.png` — 原客户端 class112 / bg177 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-113.png` — 原客户端 class113 / bg178 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-114.png` — 原客户端 class114 / bg181 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-115.png` — 原客户端 class115 / bg182 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-116.png` — 原客户端 class116 / bg183 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-117.png` — 原客户端 class117 / bg184 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-118.png` — 原客户端 class118 / bg185 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-119.png` — 原客户端 class119 / bg191 的完整静态语义证据；仅供参照。

### 第 06 页

成图：[contact-native-light-dark-06.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-06.png)；资源编号：192, 193, 194, 197, 198, 199, 200, 201, 202, 203, 225, 226, 227, 228, 229, 230, 231, 232, 233, 234, 236, 237, 238, 239。

bg191–239: child and mascot portraits, bridge, pagoda, underwater, mushrooms, flame and swirls preserve separate subjects.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-06.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-120.png` — 原客户端 class120 / bg192 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-121.png` — 原客户端 class121 / bg193 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-122.png` — 原客户端 class122 / bg194 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-123.png` — 原客户端 class123 / bg197 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-124.png` — 原客户端 class124 / bg198 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-125.png` — 原客户端 class125 / bg199 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-126.png` — 原客户端 class126 / bg200 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-127.png` — 原客户端 class127 / bg201 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-128.png` — 原客户端 class128 / bg202 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-129.png` — 原客户端 class129 / bg203 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-130.png` — 原客户端 class130 / bg225 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-131.png` — 原客户端 class131 / bg226 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-132.png` — 原客户端 class132 / bg227 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-133.png` — 原客户端 class133 / bg228 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-134.png` — 原客户端 class134 / bg229 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-135.png` — 原客户端 class135 / bg230 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-136.png` — 原客户端 class136 / bg231 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-137.png` — 原客户端 class137 / bg232 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-138.png` — 原客户端 class138 / bg233 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-139.png` — 原客户端 class139 / bg234 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-140.png` — 原客户端 class140 / bg236 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-141.png` — 原客户端 class141 / bg237 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-142.png` — 原客户端 class142 / bg238 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-143.png` — 原客户端 class143 / bg239 的完整静态语义证据；仅供参照。

### 第 07 页

成图：[contact-native-light-dark-07.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-07.png)；资源编号：240, 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255, 256, 257, 258, 259, 260, 261, 262, 263。

bg240–263: Q armoured children, leaf and wing motifs, own plaques and paired stage designs are readable; bg254/bg255 intentionally share the true source-alias art.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-07.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-144.png` — 原客户端 class144 / bg240 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-145.png` — 原客户端 class145 / bg241 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-146.png` — 原客户端 class146 / bg242 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-147.png` — 原客户端 class147 / bg243 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-148.png` — 原客户端 class148 / bg244 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-149.png` — 原客户端 class149 / bg245 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-150.png` — 原客户端 class150 / bg246 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-151.png` — 原客户端 class151 / bg247 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-152.png` — 原客户端 class152 / bg248 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-153.png` — 原客户端 class153 / bg249 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-154.png` — 原客户端 class154 / bg250 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-155.png` — 原客户端 class155 / bg251 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-156.png` — 原客户端 class156 / bg252 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-157.png` — 原客户端 class157 / bg253 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-158.png` — 原客户端 class158 / bg254 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-159.png` — 原客户端 class159 / bg256 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-160.png` — 原客户端 class160 / bg257 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-161.png` — 原客户端 class161 / bg258 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-162.png` — 原客户端 class162 / bg259 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-163.png` — 原客户端 class163 / bg260 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-164.png` — 原客户端 class164 / bg261 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-165.png` — 原客户端 class165 / bg262 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-166.png` — 原客户端 class166 / bg263 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-167.png` — 原客户端 class167 / bg264 的完整静态语义证据；仅供参照。

### 第 08 页

成图：[contact-native-light-dark-08.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-08.png)；资源编号：264, 265, 266, 267, 268, 269, 270, 271, 272, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 287, 288。

bg264–288: hearts, hands, small cottages, coast, temple, river, crystals, court and mushroom house retain distinct icon subjects.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-07.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-08.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-144.png` — 原客户端 class144 / bg240 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-145.png` — 原客户端 class145 / bg241 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-146.png` — 原客户端 class146 / bg242 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-147.png` — 原客户端 class147 / bg243 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-148.png` — 原客户端 class148 / bg244 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-149.png` — 原客户端 class149 / bg245 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-150.png` — 原客户端 class150 / bg246 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-151.png` — 原客户端 class151 / bg247 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-152.png` — 原客户端 class152 / bg248 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-153.png` — 原客户端 class153 / bg249 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-154.png` — 原客户端 class154 / bg250 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-155.png` — 原客户端 class155 / bg251 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-156.png` — 原客户端 class156 / bg252 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-157.png` — 原客户端 class157 / bg253 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-158.png` — 原客户端 class158 / bg254 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-159.png` — 原客户端 class159 / bg256 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-160.png` — 原客户端 class160 / bg257 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-161.png` — 原客户端 class161 / bg258 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-162.png` — 原客户端 class162 / bg259 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-163.png` — 原客户端 class163 / bg260 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-164.png` — 原客户端 class164 / bg261 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-165.png` — 原客户端 class165 / bg262 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-166.png` — 原客户端 class166 / bg263 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-167.png` — 原客户端 class167 / bg264 的完整静态语义证据；仅供参照。

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-168.png` — 原客户端 class168 / bg265 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-169.png` — 原客户端 class169 / bg266 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-170.png` — 原客户端 class170 / bg267 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-171.png` — 原客户端 class171 / bg268 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-172.png` — 原客户端 class172 / bg269 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-173.png` — 原客户端 class173 / bg270 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-174.png` — 原客户端 class174 / bg271 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-175.png` — 原客户端 class175 / bg272 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-176.png` — 原客户端 class176 / bg274 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-177.png` — 原客户端 class177 / bg275 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-178.png` — 原客户端 class178 / bg276 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-179.png` — 原客户端 class179 / bg277 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-180.png` — 原客户端 class180 / bg278 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-181.png` — 原客户端 class181 / bg279 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-182.png` — 原客户端 class182 / bg280 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-183.png` — 原客户端 class183 / bg281 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-184.png` — 原客户端 class184 / bg282 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-185.png` — 原客户端 class185 / bg283 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-186.png` — 原客户端 class186 / bg284 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-187.png` — 原客户端 class187 / bg285 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-188.png` — 原客户端 class188 / bg286 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-189.png` — 原客户端 class189 / bg287 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-190.png` — 原客户端 class190 / bg288 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-191.png` — 原客户端 class191 / bg289 的完整静态语义证据；仅供参照。

### 第 09 页

成图：[contact-native-light-dark-09.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-09.png)；资源编号：289, 290, 291, 292, 293, 294, 295, 296, 297, 298, 299, 300, 301, 302, 303, 304, 305, 306, 307, 308, 309, 310, 311, 312。

bg289–312: gate, lotus, dragon, bird, moon tower, talismans, scrolls, own Q children, lion, rabbits and book house show no visible missing components.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-08.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-09.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-168.png` — 原客户端 class168 / bg265 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-169.png` — 原客户端 class169 / bg266 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-170.png` — 原客户端 class170 / bg267 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-171.png` — 原客户端 class171 / bg268 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-172.png` — 原客户端 class172 / bg269 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-173.png` — 原客户端 class173 / bg270 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-174.png` — 原客户端 class174 / bg271 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-175.png` — 原客户端 class175 / bg272 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-176.png` — 原客户端 class176 / bg274 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-177.png` — 原客户端 class177 / bg275 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-178.png` — 原客户端 class178 / bg276 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-179.png` — 原客户端 class179 / bg277 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-180.png` — 原客户端 class180 / bg278 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-181.png` — 原客户端 class181 / bg279 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-182.png` — 原客户端 class182 / bg280 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-183.png` — 原客户端 class183 / bg281 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-184.png` — 原客户端 class184 / bg282 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-185.png` — 原客户端 class185 / bg283 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-186.png` — 原客户端 class186 / bg284 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-187.png` — 原客户端 class187 / bg285 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-188.png` — 原客户端 class188 / bg286 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-189.png` — 原客户端 class189 / bg287 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-190.png` — 原客户端 class190 / bg288 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-191.png` — 原客户端 class191 / bg289 的完整静态语义证据；仅供参照。

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-192.png` — 原客户端 class192 / bg290 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-193.png` — 原客户端 class193 / bg291 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-194.png` — 原客户端 class194 / bg292 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-195.png` — 原客户端 class195 / bg293 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-196.png` — 原客户端 class196 / bg294 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-197.png` — 原客户端 class197 / bg295 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-198.png` — 原客户端 class198 / bg296 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-199.png` — 原客户端 class199 / bg297 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-200.png` — 原客户端 class200 / bg298 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-201.png` — 原客户端 class201 / bg299 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-202.png` — 原客户端 class202 / bg300 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-203.png` — 原客户端 class203 / bg301 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-204.png` — 原客户端 class204 / bg302 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-205.png` — 原客户端 class205 / bg303 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-206.png` — 原客户端 class206 / bg304 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-207.png` — 原客户端 class207 / bg305 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-208.png` — 原客户端 class208 / bg306 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-209.png` — 原客户端 class209 / bg307 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-210.png` — 原客户端 class210 / bg308 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-211.png` — 原客户端 class211 / bg309 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-212.png` — 原客户端 class212 / bg310 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-213.png` — 原客户端 class213 / bg311 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-214.png` — 原客户端 class214 / bg312 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-215.png` — 原客户端 class215 / bg313 的完整静态语义证据；仅供参照。

### 第 10 页

成图：[contact-native-light-dark-10.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-10.png)；资源编号：313, 314, 315, 316, 317, 318, 319, 320, 321, 322, 324, 325, 326, 327, 328, 330, 331, 333, 334, 335, 336, 337, 338, 339。

bg313–339: house, cat, banner, hearts, vortex, flame child, mascot, gourds, mask, lights and garden/courtyard scenes remain readable.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-09.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-10.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-192.png` — 原客户端 class192 / bg290 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-193.png` — 原客户端 class193 / bg291 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-194.png` — 原客户端 class194 / bg292 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-195.png` — 原客户端 class195 / bg293 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-196.png` — 原客户端 class196 / bg294 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-197.png` — 原客户端 class197 / bg295 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-198.png` — 原客户端 class198 / bg296 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-199.png` — 原客户端 class199 / bg297 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-200.png` — 原客户端 class200 / bg298 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-201.png` — 原客户端 class201 / bg299 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-202.png` — 原客户端 class202 / bg300 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-203.png` — 原客户端 class203 / bg301 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-204.png` — 原客户端 class204 / bg302 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-205.png` — 原客户端 class205 / bg303 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-206.png` — 原客户端 class206 / bg304 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-207.png` — 原客户端 class207 / bg305 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-208.png` — 原客户端 class208 / bg306 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-209.png` — 原客户端 class209 / bg307 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-210.png` — 原客户端 class210 / bg308 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-211.png` — 原客户端 class211 / bg309 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-212.png` — 原客户端 class212 / bg310 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-213.png` — 原客户端 class213 / bg311 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-214.png` — 原客户端 class214 / bg312 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-215.png` — 原客户端 class215 / bg313 的完整静态语义证据；仅供参照。

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-216.png` — 原客户端 class216 / bg314 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-217.png` — 原客户端 class217 / bg315 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-218.png` — 原客户端 class218 / bg316 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-219.png` — 原客户端 class219 / bg317 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-220.png` — 原客户端 class220 / bg318 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-221.png` — 原客户端 class221 / bg319 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-222.png` — 原客户端 class222 / bg320 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-223.png` — 原客户端 class223 / bg321 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-224.png` — 原客户端 class224 / bg322 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-225.png` — 原客户端 class225 / bg324 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-226.png` — 原客户端 class226 / bg325 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-227.png` — 原客户端 class227 / bg326 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-228.png` — 原客户端 class228 / bg327 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-229.png` — 原客户端 class229 / bg328 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-230.png` — 原客户端 class230 / bg330 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-231.png` — 原客户端 class231 / bg331 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-232.png` — 原客户端 class232 / bg333 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-233.png` — 原客户端 class233 / bg334 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-234.png` — 原客户端 class234 / bg335 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-235.png` — 原客户端 class235 / bg336 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-236.png` — 原客户端 class236 / bg337 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-237.png` — 原客户端 class237 / bg338 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-238.png` — 原客户端 class238 / bg339 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-239.png` — 原客户端 class239 / bg340 的完整静态语义证据；仅供参照。

### 第 11 页

成图：[contact-native-light-dark-11.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-11.png)；资源编号：340, 341, 342, 343, 350, 351, 352, 353, 354, 355, 356, 357, 358, 360, 362, 363, 364, 365, 366, 367, 368, 369, 370, 371。

bg340–371: panels, scrolls, Q silhouettes, ball, court, children, cats, pig, temple, cannon and question icon are distinct. bg356 has an elevated rectangular backboard, forward ring/net, single support, court, ball and two flags; no moon gate.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-10.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-11.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\repair-inputs\bg-11-class249-complete.png` — 这格完整未改RGBA裁片，实际editSource，全部组件保留
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 当前用户邮件配色/金玉纸绢材质；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 当前用户组队圆润Q手绘小物完成度；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 当前用户世界地图环境画法；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-11.png` — 原bg356球场/高架篮板/篮筐功能；拼图原图在sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-216.png` — 原客户端 class216 / bg314 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-217.png` — 原客户端 class217 / bg315 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-218.png` — 原客户端 class218 / bg316 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-219.png` — 原客户端 class219 / bg317 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-220.png` — 原客户端 class220 / bg318 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-221.png` — 原客户端 class221 / bg319 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-222.png` — 原客户端 class222 / bg320 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-223.png` — 原客户端 class223 / bg321 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-224.png` — 原客户端 class224 / bg322 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-225.png` — 原客户端 class225 / bg324 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-226.png` — 原客户端 class226 / bg325 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-227.png` — 原客户端 class227 / bg326 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-228.png` — 原客户端 class228 / bg327 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-229.png` — 原客户端 class229 / bg328 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-230.png` — 原客户端 class230 / bg330 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-231.png` — 原客户端 class231 / bg331 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-232.png` — 原客户端 class232 / bg333 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-233.png` — 原客户端 class233 / bg334 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-234.png` — 原客户端 class234 / bg335 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-235.png` — 原客户端 class235 / bg336 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-236.png` — 原客户端 class236 / bg337 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-237.png` — 原客户端 class237 / bg338 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-238.png` — 原客户端 class238 / bg339 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-239.png` — 原客户端 class239 / bg340 的完整静态语义证据；仅供参照。

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-240.png` — 原客户端 class240 / bg341 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-241.png` — 原客户端 class241 / bg342 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-242.png` — 原客户端 class242 / bg343 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-243.png` — 原客户端 class243 / bg350 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-244.png` — 原客户端 class244 / bg351 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-245.png` — 原客户端 class245 / bg352 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-246.png` — 原客户端 class246 / bg353 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-247.png` — 原客户端 class247 / bg354 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-248.png` — 原客户端 class248 / bg355 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-249.png` — 原客户端 class249 / bg356 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-250.png` — 原客户端 class250 / bg357 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-251.png` — 原客户端 class251 / bg358 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-252.png` — 原客户端 class252 / bg360 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-253.png` — 原客户端 class253 / bg362 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-254.png` — 原客户端 class254 / bg363 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-255.png` — 原客户端 class255 / bg364 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-256.png` — 原客户端 class256 / bg365 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-257.png` — 原客户端 class257 / bg366 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-258.png` — 原客户端 class258 / bg367 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-259.png` — 原客户端 class259 / bg368 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-260.png` — 原客户端 class260 / bg369 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-261.png` — 原客户端 class261 / bg370 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-262.png` — 原客户端 class262 / bg371 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-263.png` — 原客户端 class263 / bg372 的完整静态语义证据；仅供参照。

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-240.png` — 原客户端 class240 / bg341 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-241.png` — 原客户端 class241 / bg342 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-242.png` — 原客户端 class242 / bg343 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-243.png` — 原客户端 class243 / bg350 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-244.png` — 原客户端 class244 / bg351 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-245.png` — 原客户端 class245 / bg352 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-246.png` — 原客户端 class246 / bg353 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-247.png` — 原客户端 class247 / bg354 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-248.png` — 原客户端 class248 / bg355 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-249.png` — 原客户端 class249 / bg356 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-250.png` — 原客户端 class250 / bg357 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-251.png` — 原客户端 class251 / bg358 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-252.png` — 原客户端 class252 / bg360 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-253.png` — 原客户端 class253 / bg362 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-254.png` — 原客户端 class254 / bg363 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-255.png` — 原客户端 class255 / bg364 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-256.png` — 原客户端 class256 / bg365 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-257.png` — 原客户端 class257 / bg366 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-258.png` — 原客户端 class258 / bg367 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-259.png` — 原客户端 class259 / bg368 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-260.png` — 原客户端 class260 / bg369 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-261.png` — 原客户端 class261 / bg370 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-262.png` — 原客户端 class262 / bg371 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-263.png` — 原客户端 class263 / bg372 的完整静态语义证据；仅供参照。

### 第 12 页

成图：[contact-native-light-dark-12.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-12.png)；资源编号：372, 374, 375, 376, 380, 381, 382, 385, 393, 400, 401, 403, 404, 405, 407, 408, 450, 451, 457, 458, 459, 460, 461, 462。

bg372–462: seals, portraits, flame, fruit, heart pendant, day/night courts, own Q silhouettes and lamps retain distinct functions.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-11.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-12.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-240.png` — 原客户端 class240 / bg341 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-241.png` — 原客户端 class241 / bg342 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-242.png` — 原客户端 class242 / bg343 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-243.png` — 原客户端 class243 / bg350 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-244.png` — 原客户端 class244 / bg351 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-245.png` — 原客户端 class245 / bg352 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-246.png` — 原客户端 class246 / bg353 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-247.png` — 原客户端 class247 / bg354 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-248.png` — 原客户端 class248 / bg355 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-249.png` — 原客户端 class249 / bg356 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-250.png` — 原客户端 class250 / bg357 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-251.png` — 原客户端 class251 / bg358 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-252.png` — 原客户端 class252 / bg360 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-253.png` — 原客户端 class253 / bg362 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-254.png` — 原客户端 class254 / bg363 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-255.png` — 原客户端 class255 / bg364 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-256.png` — 原客户端 class256 / bg365 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-257.png` — 原客户端 class257 / bg366 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-258.png` — 原客户端 class258 / bg367 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-259.png` — 原客户端 class259 / bg368 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-260.png` — 原客户端 class260 / bg369 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-261.png` — 原客户端 class261 / bg370 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-262.png` — 原客户端 class262 / bg371 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-263.png` — 原客户端 class263 / bg372 的完整静态语义证据；仅供参照。

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-264.png` — 原客户端 class264 / bg374 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-265.png` — 原客户端 class265 / bg375 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-266.png` — 原客户端 class266 / bg376 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-267.png` — 原客户端 class267 / bg380 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-268.png` — 原客户端 class268 / bg381 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-269.png` — 原客户端 class269 / bg382 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-270.png` — 原客户端 class270 / bg385 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-271.png` — 原客户端 class271 / bg393 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-272.png` — 原客户端 class272 / bg400 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-273.png` — 原客户端 class273 / bg401 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-274.png` — 原客户端 class274 / bg403 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-275.png` — 原客户端 class275 / bg404 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-276.png` — 原客户端 class276 / bg405 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-277.png` — 原客户端 class277 / bg407 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-278.png` — 原客户端 class278 / bg408 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-279.png` — 原客户端 class279 / bg450 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-280.png` — 原客户端 class280 / bg451 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-281.png` — 原客户端 class281 / bg457 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-282.png` — 原客户端 class282 / bg458 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-283.png` — 原客户端 class283 / bg459 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-284.png` — 原客户端 class284 / bg460 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-285.png` — 原客户端 class285 / bg461 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-286.png` — 原客户端 class286 / bg462 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-287.png` — 原客户端 class287 / bg463 的完整静态语义证据；仅供参照。

### 第 13 页

成图：[contact-native-light-dark-13.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-13.png)；资源编号：463, 465, 466, 467, 468, 469, 470, 471, 472, 473, 474, 475, 476, 477, 478, 479, 480, 481, 482, 483, 484, 485, 486, 487。

bg463–487: heart variants, rabbit pair, lotus, bear, pendant, coast, dragon seat, wheel, bun, cliff, portal, map, blossoms and swing are distinct.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-12.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-13.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-264.png` — 原客户端 class264 / bg374 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-265.png` — 原客户端 class265 / bg375 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-266.png` — 原客户端 class266 / bg376 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-267.png` — 原客户端 class267 / bg380 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-268.png` — 原客户端 class268 / bg381 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-269.png` — 原客户端 class269 / bg382 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-270.png` — 原客户端 class270 / bg385 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-271.png` — 原客户端 class271 / bg393 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-272.png` — 原客户端 class272 / bg400 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-273.png` — 原客户端 class273 / bg401 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-274.png` — 原客户端 class274 / bg403 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-275.png` — 原客户端 class275 / bg404 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-276.png` — 原客户端 class276 / bg405 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-277.png` — 原客户端 class277 / bg407 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-278.png` — 原客户端 class278 / bg408 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-279.png` — 原客户端 class279 / bg450 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-280.png` — 原客户端 class280 / bg451 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-281.png` — 原客户端 class281 / bg457 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-282.png` — 原客户端 class282 / bg458 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-283.png` — 原客户端 class283 / bg459 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-284.png` — 原客户端 class284 / bg460 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-285.png` — 原客户端 class285 / bg461 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-286.png` — 原客户端 class286 / bg462 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-287.png` — 原客户端 class287 / bg463 的完整静态语义证据；仅供参照。

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-288.png` — 原客户端 class288 / bg465 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-289.png` — 原客户端 class289 / bg466 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-290.png` — 原客户端 class290 / bg467 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-291.png` — 原客户端 class291 / bg468 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-292.png` — 原客户端 class292 / bg469 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-293.png` — 原客户端 class293 / bg470 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-294.png` — 原客户端 class294 / bg471 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-295.png` — 原客户端 class295 / bg472 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-296.png` — 原客户端 class296 / bg473 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-297.png` — 原客户端 class297 / bg474 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-298.png` — 原客户端 class298 / bg475 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-299.png` — 原客户端 class299 / bg476 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-300.png` — 原客户端 class300 / bg477 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-301.png` — 原客户端 class301 / bg478 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-302.png` — 原客户端 class302 / bg479 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-303.png` — 原客户端 class303 / bg480 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-304.png` — 原客户端 class304 / bg481 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-305.png` — 原客户端 class305 / bg482 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-306.png` — 原客户端 class306 / bg483 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-307.png` — 原客户端 class307 / bg484 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-308.png` — 原客户端 class308 / bg485 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-309.png` — 原客户端 class309 / bg486 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-310.png` — 原客户端 class310 / bg487 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-311.png` — 原客户端 class311 / bg488 的完整静态语义证据；仅供参照。

### 第 14 页

成图：[contact-native-light-dark-14.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-14.png)；资源编号：488, 489, 490, 491, 492, 493, 494, 495, 496, 498, 499, 500, 501, 502, 503, 504, 505, 506, 507, 508, 509, 510, 511, 512。

bg488–512: temple, flower variants, hearts, Q portraits, own mascot, stars, gourd, wing ornament and fireworks are legible on light/dark views.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-13.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-14.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-288.png` — 原客户端 class288 / bg465 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-289.png` — 原客户端 class289 / bg466 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-290.png` — 原客户端 class290 / bg467 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-291.png` — 原客户端 class291 / bg468 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-292.png` — 原客户端 class292 / bg469 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-293.png` — 原客户端 class293 / bg470 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-294.png` — 原客户端 class294 / bg471 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-295.png` — 原客户端 class295 / bg472 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-296.png` — 原客户端 class296 / bg473 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-297.png` — 原客户端 class297 / bg474 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-298.png` — 原客户端 class298 / bg475 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-299.png` — 原客户端 class299 / bg476 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-300.png` — 原客户端 class300 / bg477 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-301.png` — 原客户端 class301 / bg478 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-302.png` — 原客户端 class302 / bg479 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-303.png` — 原客户端 class303 / bg480 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-304.png` — 原客户端 class304 / bg481 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-305.png` — 原客户端 class305 / bg482 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-306.png` — 原客户端 class306 / bg483 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-307.png` — 原客户端 class307 / bg484 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-308.png` — 原客户端 class308 / bg485 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-309.png` — 原客户端 class309 / bg486 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-310.png` — 原客户端 class310 / bg487 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-311.png` — 原客户端 class311 / bg488 的完整静态语义证据；仅供参照。

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-312.png` — 原客户端 class312 / bg489 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-313.png` — 原客户端 class313 / bg490 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-314.png` — 原客户端 class314 / bg491 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-315.png` — 原客户端 class315 / bg492 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-316.png` — 原客户端 class316 / bg493 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-317.png` — 原客户端 class317 / bg494 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-318.png` — 原客户端 class318 / bg495 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-319.png` — 原客户端 class319 / bg496 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-320.png` — 原客户端 class320 / bg498 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-321.png` — 原客户端 class321 / bg499 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-322.png` — 原客户端 class322 / bg500 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-323.png` — 原客户端 class323 / bg501 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-324.png` — 原客户端 class324 / bg502 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-325.png` — 原客户端 class325 / bg503 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-326.png` — 原客户端 class326 / bg504 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-327.png` — 原客户端 class327 / bg505 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-328.png` — 原客户端 class328 / bg506 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-329.png` — 原客户端 class329 / bg507 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-330.png` — 原客户端 class330 / bg508 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-331.png` — 原客户端 class331 / bg509 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-332.png` — 原客户端 class332 / bg510 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-333.png` — 原客户端 class333 / bg511 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-334.png` — 原客户端 class334 / bg512 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-335.png` — 原客户端 class335 / bg513 的完整静态语义证据；仅供参照。

### 第 15 页

成图：[contact-native-light-dark-15.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-15.png)；资源编号：513, 514, 515, 516, 517, 518, 519, 520, 521, 522, 523, 524, 525, 527, 528, 529, 530, 531, 532, 533, 534, 535, 536, 538。

bg513–538: straw-hat child, scroll, winter house, mailbox, graph, rooster, snowman, paper cut, lamp, music and small spirits retain separate subjects.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-14.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-15.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-312.png` — 原客户端 class312 / bg489 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-313.png` — 原客户端 class313 / bg490 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-314.png` — 原客户端 class314 / bg491 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-315.png` — 原客户端 class315 / bg492 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-316.png` — 原客户端 class316 / bg493 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-317.png` — 原客户端 class317 / bg494 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-318.png` — 原客户端 class318 / bg495 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-319.png` — 原客户端 class319 / bg496 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-320.png` — 原客户端 class320 / bg498 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-321.png` — 原客户端 class321 / bg499 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-322.png` — 原客户端 class322 / bg500 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-323.png` — 原客户端 class323 / bg501 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-324.png` — 原客户端 class324 / bg502 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-325.png` — 原客户端 class325 / bg503 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-326.png` — 原客户端 class326 / bg504 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-327.png` — 原客户端 class327 / bg505 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-328.png` — 原客户端 class328 / bg506 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-329.png` — 原客户端 class329 / bg507 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-330.png` — 原客户端 class330 / bg508 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-331.png` — 原客户端 class331 / bg509 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-332.png` — 原客户端 class332 / bg510 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-333.png` — 原客户端 class333 / bg511 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-334.png` — 原客户端 class334 / bg512 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-335.png` — 原客户端 class335 / bg513 的完整静态语义证据；仅供参照。

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-336.png` — 原客户端 class336 / bg514 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-337.png` — 原客户端 class337 / bg515 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-338.png` — 原客户端 class338 / bg516 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-339.png` — 原客户端 class339 / bg517 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-340.png` — 原客户端 class340 / bg518 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-341.png` — 原客户端 class341 / bg519 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-342.png` — 原客户端 class342 / bg520 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-343.png` — 原客户端 class343 / bg521 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-344.png` — 原客户端 class344 / bg522 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-345.png` — 原客户端 class345 / bg523 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-346.png` — 原客户端 class346 / bg524 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-347.png` — 原客户端 class347 / bg525 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-348.png` — 原客户端 class348 / bg527 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-349.png` — 原客户端 class349 / bg528 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-350.png` — 原客户端 class350 / bg529 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-351.png` — 原客户端 class351 / bg530 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-352.png` — 原客户端 class352 / bg531 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-353.png` — 原客户端 class353 / bg532 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-354.png` — 原客户端 class354 / bg533 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-355.png` — 原客户端 class355 / bg534 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-356.png` — 原客户端 class356 / bg535 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-357.png` — 原客户端 class357 / bg536 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-358.png` — 原客户端 class358 / bg538 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-359.png` — 原客户端 class359 / bg539 的完整静态语义证据；仅供参照。

### 第 16 页

成图：[contact-native-light-dark-16.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-16.png)；资源编号：539, 540, 541, 542, 543, 544, 545, 546, 547, 548, 549, 550, 551, 552, 553, 554, 555, 556, 557, 558, 559, 560, 561, 562。

bg539–562: ribbons, feathers, flowers, star field, Q child portraits, lamp, cottage, pavilion, moon town, boats and paired figure signs are distinct.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-15.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-16.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-336.png` — 原客户端 class336 / bg514 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-337.png` — 原客户端 class337 / bg515 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-338.png` — 原客户端 class338 / bg516 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-339.png` — 原客户端 class339 / bg517 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-340.png` — 原客户端 class340 / bg518 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-341.png` — 原客户端 class341 / bg519 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-342.png` — 原客户端 class342 / bg520 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-343.png` — 原客户端 class343 / bg521 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-344.png` — 原客户端 class344 / bg522 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-345.png` — 原客户端 class345 / bg523 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-346.png` — 原客户端 class346 / bg524 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-347.png` — 原客户端 class347 / bg525 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-348.png` — 原客户端 class348 / bg527 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-349.png` — 原客户端 class349 / bg528 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-350.png` — 原客户端 class350 / bg529 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-351.png` — 原客户端 class351 / bg530 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-352.png` — 原客户端 class352 / bg531 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-353.png` — 原客户端 class353 / bg532 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-354.png` — 原客户端 class354 / bg533 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-355.png` — 原客户端 class355 / bg534 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-356.png` — 原客户端 class356 / bg535 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-357.png` — 原客户端 class357 / bg536 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-358.png` — 原客户端 class358 / bg538 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-359.png` — 原客户端 class359 / bg539 的完整静态语义证据；仅供参照。

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-360.png` — 原客户端 class360 / bg540 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-361.png` — 原客户端 class361 / bg541 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-362.png` — 原客户端 class362 / bg542 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-363.png` — 原客户端 class363 / bg543 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-364.png` — 原客户端 class364 / bg544 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-365.png` — 原客户端 class365 / bg545 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-366.png` — 原客户端 class366 / bg546 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-367.png` — 原客户端 class367 / bg547 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-368.png` — 原客户端 class368 / bg548 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-369.png` — 原客户端 class369 / bg549 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-370.png` — 原客户端 class370 / bg550 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-371.png` — 原客户端 class371 / bg551 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-372.png` — 原客户端 class372 / bg552 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-373.png` — 原客户端 class373 / bg553 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-374.png` — 原客户端 class374 / bg554 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-375.png` — 原客户端 class375 / bg555 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-376.png` — 原客户端 class376 / bg556 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-377.png` — 原客户端 class377 / bg557 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-378.png` — 原客户端 class378 / bg558 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-379.png` — 原客户端 class379 / bg559 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-380.png` — 原客户端 class380 / bg560 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-381.png` — 原客户端 class381 / bg561 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-382.png` — 原客户端 class382 / bg562 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-383.png` — 原客户端 class383 / bg563 的完整静态语义证据；仅供参照。

### 第 17 页

成图：[contact-native-light-dark-17.png](E:/work/qqtang-daoist-remake/assets/native-client-ui/bg-extra-v1/contact-native-light-dark-17.png)；资源编号：563, 564, 565, 566, 567。

bg563–567: pine bridge, warm town, water rabbit, red cloud ornament and night pavilion retain their individual scene silhouettes.

实际参考图：

- `E:\work\qqtang-daoist-remake\references\image\current-20261127\01-mail-event.png` — 用户指定邮件UI：玉绿象牙白暖金颜色、细腻金玉木绢材质；不复制UI文字或夜景人物；原图 `F:\work\image\designs\mail-ui-v1\01-mail-event.png`
- `E:\work\qqtang-daoist-remake\references\image\current-20261127\team-ui-v2.png` — 用户指定组队UI：圆润Q版细描边与小物完成度；不复制框架、文案或头像；原图 `F:\work\image\designs\team-ui-v2\team-ui-v2.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\style-reference-world-map.png` — 用户指定世界地图：Q版环境画法、石木草水材质与明亮环境色；不复制原构图、地名、UI；原图 `F:\work\image\designs\world-map-original-20260925\world-map-original.png`
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-16.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-contact-17.png` — 实际源语义/数量/方向；拼图所含原图逐张见sourceReferenceCompositeMembers

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-360.png` — 原客户端 class360 / bg540 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-361.png` — 原客户端 class361 / bg541 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-362.png` — 原客户端 class362 / bg542 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-363.png` — 原客户端 class363 / bg543 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-364.png` — 原客户端 class364 / bg544 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-365.png` — 原客户端 class365 / bg545 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-366.png` — 原客户端 class366 / bg546 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-367.png` — 原客户端 class367 / bg547 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-368.png` — 原客户端 class368 / bg548 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-369.png` — 原客户端 class369 / bg549 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-370.png` — 原客户端 class370 / bg550 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-371.png` — 原客户端 class371 / bg551 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-372.png` — 原客户端 class372 / bg552 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-373.png` — 原客户端 class373 / bg553 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-374.png` — 原客户端 class374 / bg554 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-375.png` — 原客户端 class375 / bg555 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-376.png` — 原客户端 class376 / bg556 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-377.png` — 原客户端 class377 / bg557 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-378.png` — 原客户端 class378 / bg558 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-379.png` — 原客户端 class379 / bg559 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-380.png` — 原客户端 class380 / bg560 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-381.png` — 原客户端 class381 / bg561 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-382.png` — 原客户端 class382 / bg562 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-383.png` — 原客户端 class383 / bg563 的完整静态语义证据；仅供参照。

此参考拼图所含原图：

- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-384.png` — 原客户端 class384 / bg564 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-385.png` — 原客户端 class385 / bg565 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-386.png` — 原客户端 class386 / bg566 的完整静态语义证据；仅供参照。
- `E:\work\qqtang-daoist-remake\assets\native-client-ui\bg-extra-v1\source-decoded\class-387.png` — 原客户端 class387 / bg567 的完整静态语义证据；仅供参照。

## 状态边界

没有新增静态复核阻塞。`visualAccepted`、`nativeRuntimeVerified`、`installedToClient`、`fullGameArtComplete` 都保持 false。此次没有启动原程序，没有操作 Git、提供的客户端目录或发布包。后续合包必须使用上述新 manifest SHA。

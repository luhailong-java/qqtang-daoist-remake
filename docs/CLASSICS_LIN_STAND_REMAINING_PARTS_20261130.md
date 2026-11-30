# 林冲站立剩余部件：足、鞋与长枪窗口

结论：当前还没有完整黑金靴或完整长枪候选。Role15默认foot2是共用底足，leg11501是私有红白鞋覆盖。只重画leg不能替换其窗口外的旧足像素；foot2直接改成林冲专属靴会影响另外8个默认角色。长枪没有已证的独立默认层或手挂点，本审计不新增绑定、不改偏移，不把联合包围框当武器绘制许可。

## 原生足/鞋窗口（actor100，右/下边界不含）

| 帧/静态观察视向 | foot2尺寸/rect | leg11501尺寸/rect | foot2中leg窗外可见像素 |
|---|---|---|---:|
| 0 / right | [11, 7] / [45, 74, 56, 81] | [11, 6] / [45, 75, 56, 81] | 5 |
| 1 / back | [16, 8] / [42, 73, 58, 81] | [16, 3] / [42, 78, 58, 81] | 62 |
| 2 / left | [11, 7] / [44, 74, 55, 81] | [11, 6] / [44, 75, 55, 81] | 5 |
| 3 / front | [16, 8] / [42, 73, 58, 81] | [16, 3] / [42, 78, 58, 81] | 62 |

四帧leg窗全部包含在foot2窗内，联合范围没有增加。foot1侧视为11×6、foot2侧视11×7；二者前后视均16×8。二者各有4帧/4方向，一帧前后视可含双足；编号1/2不是左右脚编号。资源变体的性别/设计分类语义仍为null，未从目录名或数字推断。具体颜色、完整RGBA哈希和逐像素源回读见JSON。

foot1站立默认消费者为10个RoleID（[1, 2, 6, 8, 9, 12, 13, 19, 20, 21]）；foot2为9个（[3, 4, 5, 7, 14, 15, 16, 18, 22]）。默认共享足不按某一位人物专属衣饰直接重画。

现有固定共同参考视口为actor原点[40,72]、20×10，完整包含foot1/foot2/leg的全部12张原RGBA；逐张放入与裁回完全相等。此视口只是技术参考，不表示新靴已画好或已经获准改变共享层。

## 长枪及层序

Role15 stand/walk只有hair、face、cloth、leg、head、body、foot、mouth；没有cap/npack/fpack/shose/neck/cladorn默认字段，相同11501编号的上述stand资源在原ZIP与object.pkg中也不存在。源角色原来无持枪，批准的林冲母版有一杆完整红缨枪，两者不能靠名称硬接。

既有八层窗口的联合界与全部逐帧rect均已记录；联合界包含空隙和共享裸部件，不能视作一整张可自由画武器的矩形。个人face/hair/cloth/leg窗口在后/前视y=76、77整行没有覆盖；若拟定枪杆需要经过这些行，就需另行证明合法层与固定注册。没有母版到actor100的已批转换，也没有手/枪挂点，因而既不认定完整枪已合法显示，也不声称任何可能设计都做不到。player_z.ini提供的是绘制层序，不是手挂点。

## 已实际查看与边界

实际打开8张独立源层四视图、源8层总表/原角色合成、旧/新3层诊断和新5层诊断。新5层仍无腿足和武器，头身间空行及hair越窗由该批原报告保留；不拿诊断图作完整人物验收。本任务不再延伸角色分层生产，新重点由根线程转向用户指定UI参考的一致性。

[完整证据及源图绝对路径](../assets/native-client-characters/player-pilot-v1/classics-stand-foot-evidence-v1/evidence.json) · [摘要JSON](CLASSICS_LIN_STAND_REMAINING_PARTS_20261130.json) · [足1/足2/鞋12倍源参考](../assets/native-client-characters/player-pilot-v1/classics-stand-foot-evidence-v1/source-foot1-foot2-leg-12x.png)。

## 技术参考图清单

- 拼图 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-foot1-foot2-leg-12x.png`，只读源RGBA解码、固定视口与NEAREST缩放，未调用模型。其全部原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-decoded\foot1_stand\frame-000.png` — object/foot/foot1_stand.img / f0；对应共同视口 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-viewports\foot1_stand\frame-000.png`。
  - `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-decoded\foot1_stand\frame-001.png` — object/foot/foot1_stand.img / f1；对应共同视口 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-viewports\foot1_stand\frame-001.png`。
  - `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-decoded\foot1_stand\frame-002.png` — object/foot/foot1_stand.img / f2；对应共同视口 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-viewports\foot1_stand\frame-002.png`。
  - `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-decoded\foot1_stand\frame-003.png` — object/foot/foot1_stand.img / f3；对应共同视口 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-viewports\foot1_stand\frame-003.png`。
  - `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-decoded\foot2_stand\frame-000.png` — object/foot/foot2_stand.img / f0；对应共同视口 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-viewports\foot2_stand\frame-000.png`。
  - `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-decoded\foot2_stand\frame-001.png` — object/foot/foot2_stand.img / f1；对应共同视口 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-viewports\foot2_stand\frame-001.png`。
  - `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-decoded\foot2_stand\frame-002.png` — object/foot/foot2_stand.img / f2；对应共同视口 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-viewports\foot2_stand\frame-002.png`。
  - `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-decoded\foot2_stand\frame-003.png` — object/foot/foot2_stand.img / f3；对应共同视口 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-viewports\foot2_stand\frame-003.png`。
  - `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-decoded\leg11501_stand\frame-000.png` — object/leg/leg11501_stand.img / f0；对应共同视口 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-viewports\leg11501_stand\frame-000.png`。
  - `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-decoded\leg11501_stand\frame-001.png` — object/leg/leg11501_stand.img / f1；对应共同视口 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-viewports\leg11501_stand\frame-001.png`。
  - `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-decoded\leg11501_stand\frame-002.png` — object/leg/leg11501_stand.img / f2；对应共同视口 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-viewports\leg11501_stand\frame-002.png`。
  - `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-decoded\leg11501_stand\frame-003.png` — object/leg/leg11501_stand.img / f3；对应共同视口 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-viewports\leg11501_stand\frame-003.png`。
- 拼图 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-foot2-common-viewport-2x2.png`，只读源RGBA解码、固定视口与NEAREST缩放，未调用模型。其全部原图：
  - `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-decoded\foot2_stand\frame-000.png` — object/foot/foot2_stand.img / f0；对应共同视口 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-viewports\foot2_stand\frame-000.png`。
  - `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-decoded\foot2_stand\frame-001.png` — object/foot/foot2_stand.img / f1；对应共同视口 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-viewports\foot2_stand\frame-001.png`。
  - `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-decoded\foot2_stand\frame-002.png` — object/foot/foot2_stand.img / f2；对应共同视口 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-viewports\foot2_stand\frame-002.png`。
  - `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-decoded\foot2_stand\frame-003.png` — object/foot/foot2_stand.img / f3；对应共同视口 `E:\work\qqtang-daoist-remake\assets\native-client-characters\player-pilot-v1\classics-stand-foot-evidence-v1\source-viewports\foot2_stand\frame-003.png`。

源字节、全部原图/技术输出SHA保留在source-reference-inputs.json。没有修改INI/offset/原生资源、没有GUI/原程序运行/新美术生成/Git或客户端操作。

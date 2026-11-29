# 道家Q版剩余背饰库存候选

参考用户提供《QQ堂》QQTang-Local v1.3.4固定ZIP，静态核对140条fpack路径、140原位、140独立完整RGBA。排除旧inventory六项1/2/3/13/15/18；与旧批合计146条库存路径，不能因此认为对应世界动作或挂点完成。

逐源SHA/完整DIMG/rawoffset/真实catalog版本+resourceNumber证据见source-records.json。所有旧品牌、人物与IP物件以原创道家Q造型替代，单翼/双翼/四翼/六翼、书镜/旗/刀剑/弓箭/玩偶/机械背饰按实际源功能分别画，不蒙原Alpha，不通用一图填ID。

完整原母图和矩形归属cell保留。原raw的24px边界、48px带、名义3px沟槽不足均保留逐项WARN；实际归属3px透明走廊不能含Alpha≥8，有真背景或跨界主体则阻止。包装只在完整原RGBA cell四周增加24px真实Alpha0，原区域RGBA逐字节一致，不抠背景、不删离散组件、无最大连通域。之后整格等比fit进原native尺寸，源frameOffset/mode和所有非pixel字节保持不变，Alpha≥8裁切必须0，低Alpha1..7尾裁切逐项计数。

六张原母图保留；其中155云卷翼与156粉凤翼间有真实Alpha8..10雾，只有这两件采用一次真实双件修稿，其他138件全部沿用原v1。原05第2行中界768→766，避免另外25个A8..9边缘像素；第3行两件原雾不在代码去除，历史失败值与原完整RGBA裁片保留。当前选用7张真实母图，已核上游真实生成/编辑共7次；原raw WARN共188条，完整值/阈值/文件见master-grid-audit.json。PNG字节/像素/模式/尺寸、native回读及完整来源链重放；转换器不调用模型。

用户视觉、实际客户端、原时序、世界动作/挂点与整款游戏仍待验。未操作GUI、原程序、实际客户端或Git。

重放：scripts/build-native-fpack-extra.py --check；源计划重放：--source --check；只读母图检查：--gate。

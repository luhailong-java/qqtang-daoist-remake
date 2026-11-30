# 林冲stand衣发与短颈：真实试制与接续

本批实际builtin生成3张：青灰金玉短袍、黑发乌冠、既有私有脸的短颈真实编辑。每次实际重新打开4/4/5张匹配图并附加；全部源RGBA、不可变请求、prompt/submission/result/raw及sidecar保留。模型和质量未知，不作猜测。[逐成图参考绝对路径、用途与拼图全部原图](../assets/native-client-characters/player-pilot-v1/classics-lin-wardrobe-v1/REFERENCE_IMAGES.md)。

共同local viewport在生成前固定：cloth26×18原点[37,59]；hair48×40原点[26,22]；face36×36原点[32,27]。12个完整源PNG逐字节RGBA往返证明通过，分别1296、5788、4356源像素。未用生成bboxfit、逐帧移动或源Alpha蒙皮。默认stand没有独立cap槽，黑武冠随私有hair绘制。

cloth实际1507×1044，比请求13:9少1列，原strict aspect失败保留。获root明确技术许可后仅在整页右侧新增1列真正透明，得到1508×1044；完整1507RGBA逐字节不变，原raw外缘和中线包络A≥8均0，全4格统一29倍逆变换。归一化后cloth4向窗外A≥8为0，但衣领实际偏低/小，不能以尺寸门禁替代整人语义。

hair实际1374×1145，精确6:5；四向A≥8越窗为13/20/12/0，前三向仍失败，完整失败像素保留，没有裁掉再报通过。face短颈实际1254方图，4向窗外A≥8均0，原眉眼/短髯仍可辨；实际A8下边界仍是59，没有达到原face允许y61的连接目标。

实际打开new-only5层叠图，头和衣仍明显分离，hair前三向有越窗，腿足和黑眼镜处理未包含。完整stand语义失败，原生导出0；不以旧层混合当新林冲、不改offset/窗口。接续须真实上提/扩充衣领到其原允许y60/61、真实补私有短颈到y61，并真实修hair前三向；原失败记录和本批3返回保留，不超本轮3次调用。

`python -B scripts/build-classics-lin-wardrobe.py --prepare --check`、`--audit --check`、`--normalize-cloth --check`、`--stack --check`、`--catalogue --check`只读重放各阶段。原脚本/旧7返回未改；未操作Git/客户端/聚合包/配置，未GUI、未原程序。


# 林冲衣发/短颈v2接续冻结

此v2新增2次真实builtin编辑，连[首轮3返回](CLASSICS_LIN_WARDROBE_20261130.md)累计5次。实际输入分别为failed raw、匹配source局部、批准Linraw和当前叠层；face另用精确actor59/60/61与短颈目标注释图取代普通叠层。每次4输入均在调用前实际打开并附加。原请求、返回、sidecar、初始strictFAIL和所有失败像素保留。[逐成图参考与拼图全部原图](../assets/native-client-characters/player-pilot-v1/classics-lin-wardrobe-v1/fixes-v2/REFERENCE_IMAGES_V2.md)。

去除了通用“宽阔透明外侧”以及整人6%/8%留白约束，注册部件只服从原source窗与透明ownership。hair真实v2四向窗外A8为0/0/9/0，前两向修好，左向仍有9像素越窗，正面通过。face真实v2四向原窗通过，但A8下边界59/60/59/60仍未达到actor61目标。没有靠移动图层、扩native窗或裁/擦像素假称修好。

实际打开完整new-only5层v2叠图：头衣仍断开、衣领偏低，腿足和默认黑眼镜处理未包含，完整stand语义FAIL、原生导出0。原face头脸和短髯保留，只是短颈连接仍不足；技术窗口通过不能当成角色成品或用户画风验收。根线程按用户新反馈优先处理UI风格一致性，此scope停止继续生图。

`fixes-v2/pipeline.py --prepare/--audit/--stack/--catalogue --check`可逐阶段只读复现。未操作Git、原客户端、聚合包、配置、原PYC/INI；全部画面仍待用户验收。


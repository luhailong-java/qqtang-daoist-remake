# 仙女棒的四向背饰

仙女棒（Item 2386，npack185）的金沙月牙、星心、玉柄和朱绳取自项目同号库存原画的造型与材质。新逐向绘制使用原生杆芯和挂点的几何测量。窄侧收折月牙，前后方向保留完整星心，另绘随步飘动的光迹与小流苏。 [库存原画](../../native-client-ui/npack-extra-v1/painted-cells/class-110.png) · [双角色站姿合成](preview/01.png) · [原位四向行走帧](preview/walk.png)

两条原生资源各 24 帧，保留 100×100 声明画布、RGB565 编码、逐帧偏移和东西镜像。原来的站走二进制一致，替换后继续共用同一帧序列。逐帧读回的最低轮廓重叠为 0.5553，240 项关羽和赵云的 A32／A128 面部遮挡上限均通过。隔离安装、重复应用和字节恢复已通过，实机播放待验收。 [安装清单](manifest.json) · [原生格式](source-contract.json) · [逐帧验证](render-evidence.json) · [隔离回执](fixture-receipt.json)

~~~powershell
python -B assets/native-client-world/spring-native-moonwish-wand-back-v1/prepare.py --check --fixture
~~~

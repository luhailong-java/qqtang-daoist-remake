# 道家春节对局背饰转面

这批装配沿用真实商品对应的原生 nPack 站立和行走资源。每件独立绘制东、北、南三视，西向沿用原生镜像关系。装帧保留各方向的原生帧矩形、挂点、节拍、角色层深及脸部遮挡上限。刚性本体和随节拍变化的光效分别定位，光效的扩散沿原生帧的可见范围变化。

| 商品及资源 | 对局背饰 | 三视母图 | 生图实际输入 |
| --- | --- | --- | --- |
| 2286 / nPack171 | 玄蛇玉令，蛇纹玉令配短青烟 | [母图](2286/master.png) | [收藏画](../../native-client-ui/npack-extra-v1/painted-cells/class-101.png) |
| 2289 / nPack174 | 赤绣鎏金双月，月弧镂纹嵌红丝 | [母图](2289/master.png) | [收藏画](../../native-client-ui/npack-extra-v1/painted-cells/class-103.png) |
| 2381 / nPack180 | 青玉三歧，叶脉玉锋配如意结 | [母图](2381/master.png) | [收藏画](../../native-client-ui/npack-extra-v1/painted-cells/class-106.png) |
| 2644 / nPack196 | 双日鎏金铃槌，日轮槌面配青玉 | [母图](2644/master.png) | [收藏画](../../native-client-ui/npack-extra-v1/painted-cells/class-118.png) |
| 2649 / nPack201 | 碧环烛刃，青玉环柄配暖烛光 | [母图](2649/master.png) | [收藏画](../../native-client-ui/npack-extra-v1/painted-cells/class-123.png) |
| 2932 / nPack216 | 赤漆蝎灯，绛红夹臂配分节灯尾 | [母图](2932/master.png) | [收藏画](../../native-client-ui/npack-extra-v1/painted-cells/class-129.png) |
| 3030 / nPack228 | 花绣绕身绫，桃红织物配云纹金线 | [母图](3030/master.png) | [收藏画](../../native-client-ui/npack-extra-v1/painted-cells/class-134.png) |
| 4146 / nPack262 | 牙白金箍签卷，牙白卷轴配金漆封筒 | [母图](4146/master.png) | [收藏画](../../native-client-ui/npack-extra-v1/painted-cells/class-156.png) |

各商品目录的 `master.png.generation.json` 记录实际上传图、母图、调用参数及其摘要。方向缩图、四方向逐帧接触表、原生导出及逐帧 PNG 随商品目录交付。

[装配清单](manifest.json)记录实际安装路径与像素回读源，[逐帧检查](render-evidence.json)记录每帧轮廓交叠、挂点和面部遮挡，[隔离验证](fixture-receipt.json)记录应用、重复安装和恢复原样的结果。使用同一装配器执行 `prepare.py --check --fixture` 可复验交付。

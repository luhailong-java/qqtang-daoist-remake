# 商城面饰第二批

38 件配饰的 76 条站走路径共读回 1,728 个非空帧位。以同编号已装配库存原画派生近侧镜片、窄边及脸侧轮廓。两视角镜像、同动作复帧、固定帧窗、透明空位和时间相关数据沿用原生位置。 [逐图原画与用途](ORIGINAL_ART.md) · [安装清单](manifest.json)

用关羽和赵云的实际原生脸层定位四向眼睛。逐帧按脸层坐标偏移眼区，验证 Alpha 32 和 Alpha 128 两档遮挡均未增加。需透看的镜片仅在相对原生会新增眼区覆盖的像素降低透明度，避免遮住眼睛。少数镜片的原生帧窗起点低于代表角色的眼位。完整配装仍需在各实际角色上复核世界挂点和动画播放。 [帧窗及眼区记录](render-evidence.json)

本批选择了 45 件库存。七件待补配，其中有一件行走容器含额外的 92,336 字节，其余需要另画轮廓或调整装配约束以符合世界挂点。 [待补配路径](render-evidence.json)

隔离试装、原生读回、重复安装与逐字节恢复均通过。 [隔离验证回执](fixture-receipt.json) · [叠放 1](preview/01.png) · [叠放 2](preview/02.png) · [叠放 3](preview/03.png) · [叠放 4](preview/04.png) · [叠放 5](preview/05.png) · [叠放 6](preview/06.png) · [叠放 7](preview/07.png)

```powershell
python -B assets/native-client-world/spring-native-catalog-mouth-followup-v1/prepare.py --check --fixture
```

使用 `--verify-baseline <combined.json>` 可另外核对已记录隔离客户端中各个目标路径没有包内遮挡、固定原始字节与索引未偏离。

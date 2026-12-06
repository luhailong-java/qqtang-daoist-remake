# 正式地图多帧图元

13 条原生路径保存 52 个已登记帧位。固定的原生资源表给出对应图元编号，地图索引记录 45 张使用这些图元的地图。

双向猪栏、城镇灯、双翼灵珠柱、两向悬铜灯、五舱游具、铁轨指示、紫叶骨符、蓝晶和金符台沿用已绘制的原创画稿。炸弹与推箱地图各自的角旗路径在源包内使用逐字节相同的完整数据，推箱路径复用已经读回的四帧红角旗。

逐帧保留原生宽高、带符号的图像偏移、地图图元偏移和既有帧位别名。以原生解码后的 Alpha 8 和 Alpha 32 为准，包围框最大偏差为 1 像素，覆盖面积最大差为 10.05%。现有画稿只在帧窗口内重新配准。 [实际原生尺寸预览](native-contact.png) · [配准与透明度记录](render-evidence.json)

隔离试装、重复安装和原位回滚用于验证安装状态。猪栏两个额外触发资源、各图元在实机的触发时序和用户画面验收继续独立跟踪。

全部 13 条路径已装入指定原生客户端并逐帧读回。隔离样本也完成了精确回滚。 [安装回执](installation-receipt.json)

```powershell
python -B assets/maps/spring-native-production-motion-v1/prepare.py --check
python -B assets/maps/spring-native-production-motion-v1/prepare.py --check --verify-source
```

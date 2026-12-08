# 球拍、乐器与悬挂背饰四向动作

八件同编号原创背饰，覆盖四向站立和行走，共 16 条原生路径、384 个非空帧位。球拍和两件琴分别调整宽面与侧缘。心箭尾重新布置箭扣和绸带，木笼玉灯分层保留笼身和底光，卷尾沿四向卷曲。飞心信笺在原生淡隐拍分开安排信封与飞心，桃花气球独立处理球体和系绳。 [逐图原画与用途](ORIGINAL_ART.md) · [原生叠放 1](preview/01.png) · [原生叠放 2](preview/02.png)

从固定客户端的几何、分层和相位取得挂点与外形约束，输出颜色和纹理使用同编号《灵葫大作战》原画和独立绘制的局部细节。保留各原生资源声明画布、帧偏移、帧复用、东西镜像及非像素数据。在关羽和赵云的原生面部叠放中，两个透明度档位的遮盖面积均未增加。隔离试装、逐帧读回、重复应用、逐字节恢复通过。实机触发和节拍待整包对局验收。 [安装清单](manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-catalog-held-backpack-cels-v1/prepare.py --check --fixture
```

加上 `--verify-baseline <combined.json>` 可检查隔离客户端中这 16 条松散路径的原始字节及数据包哈希。

# 林冲四向站立原生配准预览

按 Role15 的原生顺序重组右、后、左、前四个 100×100 演员画布。新导出头部底层、躯干和全黑金靴三套四向伴随层，与已有原创发冠、面部、衣衫和鞋口按各朝向的原生层序合成。左向衣摆在原躯干窗口内延长两行原画，接上靴口。四幅画面都通过了肩颈和下摆至鞋底的连续性检查。预览含 1× 与 3× 像素尺寸。 [四向预览](stand-native-review.png) · [素材及合成回执](manifest.json)

从项目已有原创 256×256 四向角色立绘和 V2 的原创头部、躯干层取样，没有调用新的图像生成。DIMG 伴随层沿用对应原生模板的帧顺序、带符号偏移及画布头，解码后逐帧比对；原素材包只提供几何、帧头和路径证据。预览采用原创黑金靴，略去旧眼镜，长枪仍缺对应的原生层。 [帧窗与层序取证](source-registration.json)

三套伴随层尚未分配实际路径。Role15 站立和走路使用共享 `head1`、`body1`、`foot2`，对应站立资源分别由 19、19、9 个角色引用。实际索引与固定档案中均未发现这三类 `11501` 专用站立资源。需要单独的 Role15 绑定和走路等动作的原生接入与实速验收。仅凭本目录无法将四向静态预览计入原生安装或动作完成量。

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-lin-composite-v4/prepare.py --check
python -B assets/native-client-characters/player-pilot-v1/classics-lin-composite-v4/prepare.py --check --verify-source
```

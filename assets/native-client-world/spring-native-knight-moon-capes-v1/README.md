# 青翎巡衣与月巡银缀披的原生四向背饰

青翎巡衣（道具 201）绘制青玉绢面、羽片纹和青铜扣；月巡银缀披（道具 202）绘制靛紫织物、银月纹和浅紫内衬。每件内置图片工具原画包含侧、背、正三向各四个姿态，左向按原生镜像导出，六拍复用关系沿用固定动作序列。 [青翎巡衣原画](201/master.png) · [实际提示词](201/prompt.txt) · [月巡银缀披原画](202/master.png) · [实际提示词](202/prompt.txt)

| 道具 | 原生路径 | 非空帧位 |
| --- | --- | ---: |
| 201 青翎巡衣 | `object/npack/npack26_stand.img`、`object/npack/npack26_walk.img` | 48 |
| 202 月巡银缀披 | `object/npack/npack27_stand.img`、`object/npack/npack27_walk.img` | 48 |

扫描林冲、关羽和赵云的原生站走图层，共重放 288 组叠放。侧向披风均在衣身一像素以内。原生窗口、顺序、偏移及非像素字节保持一致，披风顶边在原窗口内留出头饰和发梢所需空间。两件披风在 Alpha 128 下的可见头部交叠最大值均由 24 像素降为 0。实机播放、其他角色换装及穿戴观感待验收。 [原生叠放预览](native-contact.png) · [逐帧挂点与图层核验](render-evidence.json)

四条路径在指定客户端完成安装、重装和逐帧读回，原生图层顺序已核对。隔离副本通过预检、安装、字节读回、重装和恢复。 [可安装清单](knight-moon-capes-loose-overlay-v1/manifest.json) · [隔离安装回执](knight-moon-capes-loose-overlay-v1/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-knight-moon-capes-v1/prepare.py --check
```

附加 `--verify-source --fixture` 可用固定参考归档重跑隔离安装。附加 `--verify-client <目录>` 只读核对实际客户端路径和图层顺序。

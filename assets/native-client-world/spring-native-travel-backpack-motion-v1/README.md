# 旅行背饰原生站立与行走

六款旅行背饰来自项目已有的原创背饰画稿。装备入场后使用原生四向位置与六拍动作，行走时圆囊、毛绒动物和甜筒按各自的摆幅和受光变化呈现。每款都保留自身的原生透明绘制范围、像素定位、重复姿态、左右镜像、站走复用及绘制顺序。

| 道具 ID | 项目名称 | 原生资源 | 动作路径 |
| --- | --- | --- | --- |
| 1169 | 蹴云圆囊 | `npack82` | `object/npack/npack82_{stand,walk}.img` |
| 1329 | 月兔行囊 | `npack94` | `object/npack/npack94_{stand,walk}.img` |
| 1330 | 云栖考拉囊 | `npack95` | `object/npack/npack95_{stand,walk}.img` |
| 1331 | 山灵小熊囊 | `npack96` | `object/npack/npack96_{stand,walk}.img` |
| 1553 | 福豚锦囊 | `npack107` | `object/npack/npack107_{stand,walk}.img` |
| 3027 | 灵酪甜筒囊 | `npack224` | `object/npack/npack224_{stand,walk}.img` |

`manifest.json` 列出 12 条可部署路径、来源和输出哈希以及 288 个解码位置的预览。每款子目录的 `native-contact.png` 按实际 100×100 画布偏移展示四向动作，根目录同名图片放大展示各方向的首拍。`render-evidence.json` 记录逐格的透明度和变换，`source-geometry.json` 保存原生结构、路由和透明度数值。

从仓库根目录运行，需 Python 和 Pillow。独立构建校验使用提交的原创画稿和几何记录。

```powershell
python -B assets/native-client-world/spring-native-travel-backpack-motion-v1/prepare.py --check
```

原生核验从本地参考包重新读取几何，并只读确认指定客户端的装备绘制顺序、散文件哈希和资源包索引。

```powershell
python -B assets/native-client-world/spring-native-travel-backpack-motion-v1/prepare.py --check --verify-source --verify-client <client-patched>
```

已完成输出解码、静态预览和只读客户端资源核验。`nativeRuntimeVerified` 与 `userVisualAccepted` 需由游戏进程内实测和视觉验收更新。

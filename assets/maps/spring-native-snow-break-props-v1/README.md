# 雪地三种冰块的原生站立和爆毁美术

完成雪地高冰块 2002、霜冰块 2003、2012 三组资源。共 6 条包内 DIMG、15 个非空帧位。沿用已有原创站立图，新画爆毁动作，包括开裂、断片、碎散、余屑四相。 [原生像素预览](native-contact.png) · [逐帧登记](manifest.json)

| 图元 | 原生站立和爆毁逐帧 | 固定地图中的位置 |
| --- | --- | ---: |
| 2002 高冰块 | [站立](2002/stand-00.png) · [开裂](2002/die-00.png) · [断片](2002/die-01.png) · [碎散](2002/die-02.png) · [余屑](2002/die-03.png) | 21 张，915 处 |
| 2003 霜冰块 | [站立](2003/stand-00.png) · [开裂](2003/die-00.png) · [断片](2003/die-01.png) · [碎散](2003/die-02.png) · [余屑](2003/die-03.png) | 17 张，583 处 |
| 2012 霜冰块 | [站立](2012/stand-00.png) · [开裂](2012/die-00.png) · [断片](2012/die-01.png) · [碎散](2012/die-02.png) · [余屑](2012/die-03.png) | 18 张，558 处 |

2002 和 2003 的源爆毁资源字节相同，本批沿用这组同图关系。2003 和 2012 的源站立资源字节相同，本批也保留。2012 的爆毁换用白霜更重、末相碎块更密的一套。三个图元均为一格，原始偏移、帧尺寸、帧顺序和非像素字节逐条相同。原生数据中 2003、2012 保留可移动及特殊操作标志，两者各有站立和爆毁两条实际图像路径。 [地图与图元字段回读](source-geometry.json)

## 实际绘制参考

[首张透明图集](break-master-v1.png) 实传两张已有原创雪地冰块以及既有爆毁帧图集。它为共用爆毁提供前两格，为 2012 提供完整四格。 [生成回执](break-master-v1.png.generation.json)

| 实传文件绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/maps/snow/pieces/2002-snow-v1.png` | 高冰块的浅青冰面、白霜和金缝 |
| `E:/work/qqtang-daoist-remake/assets/maps/snow/pieces/2003-snow-v1.png` | 矮冰块的白霜走向和青色基底 |
| `E:/work/qqtang-daoist-remake/assets/maps/spring-native-tutorial-bun-completion-v1/break/native-break-review-2x.png` | 同项目爆毁的起裂、断片和余屑节奏 |

[后两相透明图集](break-late-master-v1.png) 实传首张图集和同两张原创冰块。它为 2002、2003 的共用爆毁提供第三、第四相，碎片沿原生窗口配准。宿主绘图工具未披露实际模型和质量。 [生成回执](break-late-master-v1.png.generation.json)

| 实传文件绝对路径 | 用途 |
| --- | --- |
| `E:/work/qqtang-daoist-remake/assets/maps/spring-native-snow-break-props-v1/break-master-v1.png` | 保持同一青冰色调、积霜位置和画法，补画更分散的后相 |
| `E:/work/qqtang-daoist-remake/assets/maps/snow/pieces/2002-snow-v1.png` | 对齐碎片的冰质和暖金裂线 |
| `E:/work/qqtang-daoist-remake/assets/maps/snow/pieces/2003-snow-v1.png` | 保持后相的霜色和蓝绿阴面 |

## 原生复验

```powershell
python -B assets/maps/spring-native-snow-break-props-v1/prepare.py --check --fixture
```

原始资源包和当前客户包均可用独立副本进行预核、安装、重复安装、解码回读与字节级回滚。运行帧时序、场内叠放及用户视觉验收待核对。 [原始资源包隔离回执](snow-break-fixture-overlay-v1/fixture-receipt.json)

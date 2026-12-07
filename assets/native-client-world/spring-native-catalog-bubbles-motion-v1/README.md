# 商城糖泡目录的原生循环

本批把 279 款已经装入商城的原创糖泡画稿接入对局驻留循环。每件用同编号的高分辨率库存原画，保留原设计的材质、主色和识别物。以原生四相各自的有形区域定位实心泡体，重新合成落地阴影和小幅移动高光。原生重复帧复用同一张成图。

[装配清单](manifest.json) 记录每条路径、PNG 和文件哈希。[逐款原画和相位](render-evidence.json) 记录实际原画、已有生图回执、可见窗和预览页。[商城路径选择](selection.json) 绑定购买项与已验收的库存图。默认糖泡、已有精选母图及四款有独立时间轴或额外原生数据的款式沿用各自交付。

每款在隔离副本验证固定画窗、偏移、编码、复帧和所有非像素字节。试装、再次应用和逐字节恢复均通过，24 张原生预览按物品顺序排列。实时倒计时与起爆衔接待实机验收。 [隔离回执](fixture-receipt.json) · [第一张原生预览](preview/01.png)

在仓库根目录使用具有 Pillow 的 Python 执行：

```powershell
python -B assets/native-client-world/spring-native-catalog-bubbles-motion-v1/prepare.py --check --fixture
```

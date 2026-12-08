# 商城背饰世界动作

本批按每件装备的高分辨率原创库存画稿制作四向站走。轮廓在原生透明度窗内逐帧核验，同一方向保持原画朝向，行走配合原位偏移、附件摆动与受光。角色预览按固定客户端的衣身、头部和背饰层深叠放。原生镜像和复帧按字节验证。

[逐件原图、导出依据及未通过项](render-evidence.json) · [原生装配清单](manifest.json) · [关羽四向叠放首页](preview/01.png) · [隔离安装与恢复](fixture-receipt.json)

可在项目根目录使用含 Pillow 的 Python 复验。实际穿戴、移动和叠放待实机验收。

```powershell
python -B assets/native-client-world/spring-native-catalog-backpacks-motion-v1/prepare.py --check --fixture
```

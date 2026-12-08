# 商城节庆礼服与战袍原生站走

16 件礼服和战袍保持项目同编号库存原画的绣样、布色和领肩样式。每件用本身的袖片与衣褶调整背向，正向保留主要装饰。四向原生画窗逐帧核对，符合原镜像与复帧后装配。

[逐图原画、背向画稿和 32 条叠放预览](render-evidence.json) · [原生装配清单](manifest.json) · [隔离试装与恢复](fixture-receipt.json)

三件衣装的现有原图需要补画对应方向，见逐图证据。实时穿戴与节拍待验收。在项目根目录使用含 Pillow 的 Python 重新验证。

```powershell
python -B assets/native-client-world/spring-native-catalog-jerseys-motion-v1/prepare.py --formal --check --fixture
```

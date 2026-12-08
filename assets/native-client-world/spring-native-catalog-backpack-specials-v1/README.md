# 小型背饰和披风补配

八件原创背饰使用各自已安装的同编号库存母图，完成四向站立和行走，共 16 条原生路径、384 个非空帧位。蝴蝶结与两件披风分别按侧向可见的单片裁配，龟壳背沿拆开安置，鲨鳍用窄投影显示，气球另外按原生绳尾位置画系线。保留各款原生声明画布、真实挂点、精确重复帧和东西镜像。 [逐图原画与用途](ORIGINAL_ART.md) · [原生叠放 1](preview/01.png) · [原生叠放 2](preview/02.png)

对关羽和赵云的实际原生角色层进行逐帧叠放采样。在配件位于面部之前的方向，Alpha 32 和 Alpha 128 两档面部遮盖均未增加。隔离预检、试装、读回、重复应用与逐字节恢复通过。原生触发、遮叠和节拍仍待实机验收。 [安装清单](manifest.json) · [装配与逐帧证据](render-evidence.json) · [隔离回执](fixture-receipt.json)

本批审查的另八件仍有具体缺项。1671 球拍正背向的拍框需要独立透视。1920、1921 两件乐器的北向上端需要单独重画。1993 尾饰和 2283 灯笼需要单独补齐原生侧向及北向轮廓。2526 卷尾和 4111 气球的侧向会增加遮面。3662 信笺的侧向翅形超出可用轮廓。 [逐件待补记录](render-evidence.json)

```powershell
python -B assets/native-client-world/spring-native-catalog-backpack-specials-v1/prepare.py --check --fixture
```

加上 `--verify-baseline <combined.json>` 可核验隔离客户端中各条原始松散路径及数据包哈希。

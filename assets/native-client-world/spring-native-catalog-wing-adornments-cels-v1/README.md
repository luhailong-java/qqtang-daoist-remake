# 翼饰正背与侧向动作

十二件原创翼饰覆盖四向站立和行走，共 24 条原生路径、576 个非空帧位。近侧单翼、正背双翼以及独立活动的翼尖按同编号库存原画拆配。鎏金羽翼分别布置两片翼面的展开角度。 [实际原画和对局用途](ORIGINAL_ART.md) · [四向叠放 1](preview/01.png) · [四向叠放 2](preview/02.png)

站立和行走均保留原生画布、偏移、复帧、东西镜像及非像素数据。按原生 `fpack` 图层对关羽和赵云逐帧检查，两档透明度的面部遮盖面积均未增加。隔离预检、试装、读回、重复应用和逐字节恢复通过。实机穿戴和播放待整包验收。 [安装清单](manifest.json) · [逐帧证据](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-catalog-wing-adornments-cels-v1/prepare.py --check --fixture
```

加上 `--verify-baseline <combined.json>` 可检查候选客户端的原本松散路径及 `object` 索引和数据包哈希。

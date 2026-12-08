# 金钩玉络四向动作

商城 3837 的侧、正背画稿由内置 ImageGen 实际参考[同编号金钩玉络原画](../../native-client-ui/fpack-extra-v1/painted-cells/class-097.png)补齐。将初稿和同编号原画再次送入 ImageGen 清除白幕，得到[最终透明双向画稿](jade-tendrils-directional-source.png)。左格用于东西侧向，右格用于正背。上下枝分别注册近侧双爪与正背四爪。 [实际参考、两次提示词及画稿 SHA](source-provenance.json)

站立和行走各 24 帧，保留原生画布、偏移、复帧、东西镜像和非像素数据。关羽和赵云的两个透明度档位面部遮盖面积均未增加。隔离试装、读回、重复应用和逐字节恢复通过。实机穿戴与播放待整包验收。 [站立四向叠放](preview/stand.png) · [行走四向叠放](preview/walk.png) · [实际帧图与资源](manifest.json) · [逐帧校验](render-evidence.json) · [隔离回执](fixture-receipt.json)

```powershell
python -B assets/native-client-world/spring-native-fpack141-jade-tendrils-v1/prepare.py --check --fixture
```

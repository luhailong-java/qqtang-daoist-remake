# 关羽原生退场和落败动作

关羽在对局退场和结算落败时使用衣层 `cloth10101_die.img` 和 `cloth10101_lose.img`。两条路径各保留四个帧位，以起势、闭眼收势、起势、闭眼收势的顺序播放。项目已有的原创结算画稿等比缩放至 71 像素画布。保留两种原生帧窗、原生偏移和地面 y81 基准。 [逐帧预览](preview.png) · [原画来源](../../../characters/classics-result-poses-v1/guan-yu/REFERENCE_IMAGES.md) · [角色路径证据](routing-evidence.json)

原包及装配包隔离副本通过装配、读回、重装和字节级回退。指定客户端两条路径已逐帧读回，触发时序与结算画面衔接待实机验收。 [原包回执](guan-yu-defeat-stock-v1/fixture-receipt.json) · [装配包回执](guan-yu-defeat-overlay-v1/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-native-defeats-v1/prepare.py --guan-yu --check --fixture
```

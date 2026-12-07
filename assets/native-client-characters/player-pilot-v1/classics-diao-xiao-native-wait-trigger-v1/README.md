# 貂蝉与小乔的彩色等待和机关反应

貂蝉以圆扇轻掩、转身再回稳，小乔以折扇、双髻和落地后的回身区分节拍。两位角色各接入等待、机关反应的彩色衣层，共四条路径、65 个非空帧位。保留原生帧窗、偏移与复帧关系，四组均经原生像素读回。 [貂蝉等待](diao-chan/wait/contact.png) · [貂蝉机关反应](diao-chan/trigger/contact.png) · [小乔等待](xiao-qiao/wait/contact.png) · [小乔机关反应](xiao-qiao/trigger/contact.png)

固定原包及当前装配副本通过试装、重装、读回和恢复。实际播放和机关触发节奏待实机验收。 [路由](routing-evidence.json) · [隔离回执](patched-overlay-v1/fixture-receipt.json) · [指定客户端读回](installation-receipt.json)

```powershell
python -B assets/native-client-characters/player-pilot-v1/classics-diao-xiao-native-wait-trigger-v1/prepare.py --check --fixture
```

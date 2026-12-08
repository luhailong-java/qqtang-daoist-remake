# 沙僧四向原生站走

沙僧（Role21）的原生默认发、脸、衣三层使用 `12101`，共 6 条 DIMG、84 帧。固定包及指定客户端使用同一份 `player21.ini`。帧窗、偏移、色深、四向顺序和帧复用保持一致。

手绘以[角色项目母稿](../../../characters/classics-masters-v1/sha-seng/master.json)、[待机](../classics-sha-seng-native-actions-v1/wait-preview.png)和[胜利动作](../classics-sha-seng-native-actions-v1/win-preview.png)为依据。保留沙金紧箍、浓髯、黛蓝外衣及赤绶。原生没有独立持杖或靴层，禅杖金环、杖身、握手及行进的鞋样在衣身帧窗内绘制。

[四向原创预览](native-contact.png)包含站姿及六个走路帧位。按透明度 48 统计，私有窗内的共享底层露出为 0，头层无露出。窗外身层站姿为 106 像素，走路为 607 像素，正向最多 51 像素。窗外脚层只在背向走路第 2、5 帧各露 5 像素。 [逐帧路由和覆盖记录](routing-evidence.json)

[固定包夹具回执](sha-seng-locomotion-stock-v1/fixture-receipt.json)及[指定客户端副本夹具回执](sha-seng-locomotion-live-v1/fixture-receipt.json)记录应用、重复应用和恢复。实机动作、换装与染色待验。

# 刘备四向原生站走

刘备（Role13）的发髻、面部、衣身、靴子使用 `11301` 的四向原生站姿和走路。共 8 条 DIMG、112 帧，保留各帧窗口、偏移、色深、朝向和复用关系。实际生效的 `player13.ini` 与固定客户端一致。

四向小冠、短须、绿肩衣和赤绶参考[刘备项目原画](../../../characters/classics-masters-v1/liu-bei/master.json)、[待机](../classics-liu-bei-sun-erniang-native-wait-trigger-v1/liu-bei/wait/contact.png)和[胜利动作](../classics-liu-bei-native-results-v1/win/preview.png)手绘。小冠随原生发髻层，双剑仅在原生衣身窗的手位保留剑柄。 [四向原画预览](native-contact.png)

以透明度 48 为可见阈值，私有窗口内未见共享底层露出。头和脚在四向站走均无露出。共享身层在专属衣身窗外，站姿共 16 像素，走路合计 336 像素，左右走路第 3、6 帧各 34 像素最多。 [逐帧记录](routing-evidence.json)

[固定包夹具回执](liu-bei-locomotion-stock-v1/fixture-receipt.json)及[指定客户端副本夹具回执](liu-bei-locomotion-live-v1/fixture-receipt.json)覆盖应用、重复应用和恢复。实机动作、换装及可选染色待验。

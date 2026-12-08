# 孙尚香四向原生站走

孙尚香（Role8）的默认发型、面部、衣身、靴子和红色束发带各用一条站姿和一条走路资源。共 10 条 DIMG、140 个帧位。新图保留了原生尺寸、朝向、偏移、像素模式及复用关系。固定客户端的 `player8.cfg` 与文本配置均指向 `10801`。

四向和步态参考项目自有的[孙尚香母图](../../../characters/classics-masters-v1/sun-shangxiang/master.json)、[待机原画](../classics-sun-hu-native-wait-trigger-v1/sun-shangxiang/wait-native-contact.png)和[结果动作](../classics-sun-shangxiang-native-results-v1/preview.png)绘制。小号角弓随衣身握手位，侧向保持 18×12 的原生衣身窗口。[四向合成预览](native-contact.png)

所测四向的窗口内无共享头、身、脚露出。窗口之外，四向站姿的共享身层共露 40 像素。走路的共享身层共露 332 像素，左右向第 3、6 帧各 28 像素最多。共享脚层只在左右走路第 2、5、6 帧露出，每向分别 3、3、16 像素。各帧统计见[路由和覆盖记录](routing-evidence.json)。这三条共享资源及角色配置仍由客户端提供。

[固定包夹具回执](sun-shangxiang-locomotion-stock-v1/fixture-receipt.json)和[已指定客户端数据副本夹具回执](sun-shangxiang-locomotion-live-v1/fixture-receipt.json)记录应用、重复应用与还原。换装、染色和实机动作观感待验。

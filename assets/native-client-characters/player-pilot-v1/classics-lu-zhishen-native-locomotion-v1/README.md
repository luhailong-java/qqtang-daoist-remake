# 鲁智深四向站立与行走

原创武僧保留淡金袖袍、青玉肩、红腰绦和木珠。四向站立 4 个帧位，四向行走各 6 个帧位。侧向以原生确认的左右镜像关联绘制，背向使用独立画稿。画面使用宿主内置图像工具，输入为项目同角色原创人物立绘。原生武器挂点另外验收。 [站立预览](stand/native-contact.png) · [行走预览](walk/native-contact.png) · [生成记录](lu-zhishen-motion-master.png.generation.json)

固定包中 109 个角色默认规则的站立和行走均已核对，只有角色 11 选择本角色的全身衣层。实际 532 字节的角色缓存优先于文本规则。原生读取表将衣层的偏移 364 和 368 映射到站立和行走。两处实际数值均为 11101。其他角色缓存无此绑定。两条封包资源保留原生帧头、顺序、偏移、光栅别名和左右像素镜像。 [原生路径与配置证据](source-geometry.json)

运行 `python -B assets/native-client-characters/player-pilot-v1/classics-lu-zhishen-native-locomotion-v1/prepare.py --check` 离线复验。持有固定参考包时可附加 `--verify-source`，附加 `--verify-client <目录>` 可核对实际角色缓存和散文件遮挡。动作速度和装备叠放待由实机验收。

两条原生路径已装入指定客户端，全部 28 个帧位已读回。 [实际安装回执](installation-receipt.json)

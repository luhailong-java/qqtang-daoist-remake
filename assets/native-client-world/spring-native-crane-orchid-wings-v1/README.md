# 素翎鹤翼与兰绢蝶翼的原生装备动作

素翎鹤翼（装备 ID 27）和兰绢蝶翼（装备 ID 25）各有四组原生位置，侧向收展和双翼合拢分别使用原创姿态。角色移动和站立各有对应文件，固定原生包中同一件装备的两个文件逐字节相同。底部编号沿用源文件的序号，挂点和偏移由原生容器保留。 [鹤翼预览](crane/native-contact.png) · [蝶翼预览](butterfly/native-contact.png)

80 个原生帧位均保留尺寸、顺序、符号偏移及原有重复关系。侧向镜像经固定源样本和新编码双重核对。透明边界容差为 1 像素，覆盖面积偏差门槛为 12%。原生四方向的实际显示顺序、与人物叠放和实速观感仍待实机验收。 [原生路径与帧窗口](source-geometry.json) · [逐帧透明度与配准](render-evidence.json)

三份透明母图通过内置图像工具完成。实际输入包括项目两件原创库存图和鹤翼首版母图。生成结果未披露模型与质量，记录中的对应字段保留为空。 [鹤翼生成记录](crane-master.png.generation.json) · [折翼生成记录](crane-open-master.png.generation.json) · [蝶翼生成记录](butterfly-master.png.generation.json)

运行 `python -B assets/native-client-world/spring-native-crane-orchid-wings-v1/prepare.py --check` 重建和比对。具有固定参考包时可加 `--verify-source` 复核原生登记。

四条装备资源已装入指定原生客户端，80 个帧位均逐帧读回。隔离安装验证了二次应用和逐字节恢复。 [安装回执](installation-receipt.json)

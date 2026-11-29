# 云火完整自有 Alpha 原生候选

2026-11-16。实际导出9份原生资源／63个声明位置／60个非空位置／38类独立自有原生RGBA。保留flame1的4、5、6三个真实空位，所有原重复及跨资源确证RGBA类精确共享新像素。源审查包含flame1–9与新增确认的flame255；冻结world-v1中的flame10及其余六特效未修改，完整源family共11路径75位。

[机器记录](NATIVE_FLAMES_OWN_20261116.json) · [清单](../assets/native-client-effects/flames-own-v1/manifest.json) · [浅深底全部原位](../assets/native-client-effects/flames-own-v1/contact-native-light-dark.png)

原始两张真实内置生成母图及实际编辑母图均保留，最终选择7张绘画来源、40个候选完整RGBA相位，其中38个实际导出。所有离散组件参与注册，没有原Alpha蒙皮、源RGB复制、软件镜像或相位静态填充。来源涵盖真实prompt／submission／result与既有flame10画法母图的证据；actualModel与actualQuality按真实返回保留null，目标配置不当作实际型号证明。

38个实际导出独立相位使用同一统一美术密度，归一化整格4倍侧长211，对应原生跨度52.75。原70%图集约定为229，现比例0.921397379913，差-7.860262%，明确记WARN，原约定没有改记通过。每母图只换算采样密度，没有逐相缩放fit。

完整自有RGBA仅作逐相显式锚点平移：完整可见组件包围范围中心对准对应原生raw窗口的几何中心。锚点依据原相位结构、原size及offset窗口；不是原挂点已验。所有平移量和依据逐相写入registration-profile-v1.json，原生单位x范围−3.75至3.75，y范围−2.75至4.25。没有原Alpha蒙皮、删除可见组件、只取最大组件或软件镜像。

裁切使用每个原size/offset窗口，所有Alpha≥8被裁切数为0；Alpha1–7在4倍注册空间的唯一相位裁切计263541，其中包含生成低透明背景／尾部，不把它称为原生像素数。全部原母图、完整RGBA分格和低透明数据保留。原帧顺序、mode、尺寸、offset、空位及全部非像素字节逐段一致，原生编码后全60位解码验证。

原B8×2母图虽通过透明沟槽，却返回2172×724长方格，末期端帽共同注册及两格点阵语义失败，未追认通过。选择v2严格4×4方形布局重新绘制，原B及其真实prompt／submission／result和失败诊断完整保留。A棕色采样仅Alpha1，保留原像素，没有程序去底。

原A在固定70%共同40工作区中同样越界，整图注册编辑及四张真实单相试画仍未精确遵从该图集约定，没有因沟槽通过或更换图号而认可原约定。root明确授权新独立技术注册：一套共同密度＋完整RGBA锚点平移。全部失败母图、量化记录和实际编辑调用证据保留，未请求其余22次重复IG。

[新独立锚点注册及全部平移](../assets/native-client-effects/flames-own-v1/registration-profile-v1.json) · [四张真实单相旧约定实测](../assets/native-client-effects/flames-own-v1/single-phase-pilots-old70-audit.json)

[独立磁盘原生全回读／原非像素字节／别名检查](../assets/native-client-effects/flames-own-v1/native-disk-audit.json)

[母图沟槽与警告](../assets/native-client-effects/flames-own-v1/master-grid-audit.json) · [共同注册与尾部](../assets/native-client-effects/flames-own-v1/registration-audit.json)

- `requested-24px-cell-margin-not-achieved`：F017，实值22，阈值24，视觉未通过。
- `requested-24px-cell-margin-not-achieved`：F018，实值23，阈值24，视觉未通过。
- `requested-24px-cell-margin-not-achieved`：F022，实值22，阈值24，视觉未通过。
- `requested-24px-cell-margin-not-achieved`：F023，实值23，阈值24，视觉未通过。
- `own-art-common-density-differs-from-initial70percent-layout`：all-selected-phases，实值0.9213973799126638，阈值1.0，视觉未通过。

flame255实际是20×20稀疏方点弱／亮脉冲，不是flame11，也没有证据证明它的游戏用途。其源首尾完全同RGBA、两类无其他火焰别名；新稿保留格阵及强弱意图，具体可读性与原生点数仍需用户确认。其他端帽上下左右仅按静态画面描述，未证明运行方向分派。

flame255本轮原生400独立点／20×20矩阵／弱亮顺序严格检查未通过，明确排除其3位、保留2独立绘画类pending；没有用原图、代码点阵或Alpha蒙皮凑齐。

本family共有11次真实内置IG调用（包括保留的失败生成／编辑），当前选择7张母图。转换器调用模型0次。root已静态查看全部9资源63槽浅深底，允许作为技术候选并入后续安装；精确图源／profile／预览哈希绑定在static-preview-review.json。这不是用户视觉批准，也不是原速／挂点／运行验收。

原fps／时间／循环、renderer offset符号、组合层级、运行、挂点与用户画面验收均未知。完整UI、整款美术及手游完成仍false。转换器未启动或修改用户客户端，未修改统一包。

重放：使用带Pillow的Python运行 `python -B scripts/build-native-flames-own.py --check`，不写文件。

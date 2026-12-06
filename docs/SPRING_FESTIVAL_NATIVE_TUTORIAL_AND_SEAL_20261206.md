# 春节原生教程缩略图与朱红五芒印

## 教程入口

四张 150 × 125 的全新春节场地图装入 `map/tutorial01_1.img`、`tutorial02_2.img`、`tutorial03_1.img`、`tutorial04_1.img`。开阔场、转角、环场、狭道各有独立预览，编码保留原 68 字节容器头和偏移。安装后核对四张图、同名四个 `.map`、客户端程序、资源包和包索引。 [实传参考与尺寸](../assets/native-client-ui/spring-tutorial-map-previews-v1/README.md) · [实际目录安装回执](native-spring-tutorial-previews-installation-20261206.json)

## 野外图元 17026

朱红五芒印新增三相，覆盖包内 `object/mapElem/common/elem26_stand.img` 的四个帧位，保留第 1、3 位的原始别名、尺寸、帧偏移和野外地图占地。已安装附加包并静态解码四帧。只变更一条包索引，原包前缀保留。 [逐图参考、回放与原生 DIMG](../assets/maps/spring-red-five-point-seal-v1/README.md) · [单项叠加清单](../assets/maps/spring-red-five-point-seal-v1/seal26-overlay-v1/manifest.json) · [三批联合读回](native-spring-seal26-installation-20261206.json)

叠加清单要求原统一美术包已安装到其固定哈希。在目标目录追加、重复安装及恢复先在隔离副本复验。已有统一包要回退或更新时，先以同一叠加清单执行 `--restore` 撤回这一项。

联合静态读回为 4,609 个图形资源、6,973 个非空帧位，包含 1,110 条包内资源和 3,499 条松散资源。原生运行、教程选页和地图实机画面待验。

## 教程回放取证

三份原生 `Tutorial*.qbv` 是有毫秒时钟的对局回放。固定源码格式与下载目录实际数据对照后，Tutorial1 绑定 `desert11_8.map`，Tutorial2 绑定 `bun06_8.map`，Tutorial3 绑定 `bomb04_8.map`。三份分别有 2,169、1,819、3,018 条记录，均逐条读取至文件末尾。这些对应的是回放内的地图，四张已安装的教程缩略图另有独立路径。

目前可复验封装、地图绑定、移动消息长度及毫秒时钟。原生回放加载的实际图层和其余消息语义仍待核验。 [静态回读记录](native-tutorial-qbv-readback-20261206.json) · [复验脚本](../scripts/inspect-tutorial-qbv.py) · [固定版本的 QBV 格式](https://github.com/kuuhaku1314/qqtang/blob/4b3a245fd985cabd4abd68ade6c282cc163d9edb/internal/game/qbv/format.go#L16-L55)

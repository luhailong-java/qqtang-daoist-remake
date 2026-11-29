# cladorn359 独立磁盘回读（2026-11-29）

359资源／359非空单帧／359独立完整RGBA类已用直接struct/Pillow程序核验。此检查器没有导入项目codec/exporter或执行原程序。

| 对象 | SHA-256 |
|---|---|
| cladorn manifest | `15c4aa1774ff956e711c42b1526c88501b0ab23cf0a8bdaa5a61e729f6810a24` |
| 独立回读JSON | `2634f3a92a34618aadf42ff5d620dcdb3e24d35e5537cb7f25b92708590fede9` |

- 359个原生文件保留原尺寸、mode、raw offset和全部非pixel字节；磁盘DIMG直接解码逐RGBA等于PNG。
- cladorn568仅静态解释65537的声明帧：43×27/mode8、像素[68,4712)、原总长5228；原头部及尾[4712,5228)的516字节逐字节保留，尾SHA固定。未知尾缀语义、完整容器认可与运行均未证实，没有删尾或降版本。
- cladorn5原库存旧字节虽等于cap52，本批实际身体几何来自自身stand第1帧；该49×30身体PNG已由直接四帧struct解码验证，源与原生联系图均核对实际display原图表，不把帽子当身体。
- 15张源联系图和15张原生source/own浅/own深联系图均按实际输入PNG重拼逐RGB相同；这是组成字节证明，不代替人工画风验收。
- 359个完整raw格与24px真Alpha0包装内区逐RGBA相同，并完整重拼15张选中真实母图；内部344个3px切带没有Alpha≥8，外边无例外。
- raw及包装格完整保留3,762,710个Alpha1..7像素。
- cladorn原生注册采用Alpha≥8内容框后.96名义scale、尺寸取整及居中LANCZOS；框外1,864,830个低Alpha尾样本不进入native，完整raw/pad仍保留。不能把该操作称为frame整格仿射或native无低Alpha省略。
- 内容框裁切丢失Alpha≥8为0，缩放后原生画布裁失Alpha≥8为0。原24px／48px留白不足及真实Alpha分布逐母图保留。
- 2,372个证据文件SHA引用核验通过。选中15张母图与全部真实历史返回分列，不把选中数当总调用数。

逐成图实际参考清单：[delivery-reference-list.json](E:/work/qqtang-daoist-remake/assets/native-client-ui/cladorn-extra-v1/delivery-reference-list.json)。

同一冻结清单的只读重放回执：[native-export-check-20261129.json](E:/work/qqtang-daoist-remake/assets/native-client-ui/cladorn-extra-v1/native-export-check-20261129.json)；SHA `171e45338a7db6bd049d8b19e776d5c4f6cf0fb4eb3b94a5a415cb729a3b4928`。

cladorn代理实际打开15张接触表的回执：[native-contact-observations-20261129.json](E:/work/qqtang-daoist-remake/assets/native-client-ui/cladorn-extra-v1/native-contact-observations-20261129.json)；SHA `2e441b57cbd136903cbc8bd8f1d8abef377839faac706c00964a7c886d51f8fe`。

本独立检查器未宣称实际打开15张接触表；接触表由cladorn代理另行实际查看。用户视觉验收、客户端运行、原时序、世界动画与整款完成均保持false。未修改cladorn目录/exporter、bundle、client或Git。

只读复查：

```powershell
& 'C:\Users\luyua\.codex\runtimes\agent-sprite-forge\Scripts\python.exe' -B scripts/verify-native-cladorn-extra-readback.py --manifest-sha256 15c4aa1774ff956e711c42b1526c88501b0ab23cf0a8bdaa5a61e729f6810a24
```

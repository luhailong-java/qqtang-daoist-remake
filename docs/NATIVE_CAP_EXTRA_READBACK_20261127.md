# cap405 独立磁盘回读（2026-11-27）

405资源／405非空单帧／405独立完整RGBA类已用直接struct/Pillow程序核验。此检查器没有导入项目codec/exporter或执行原程序。

| 对象 | SHA-256 |
|---|---|
| cap manifest | `5378ed1cfe8b251cbe28f8a735fb81ae5addfd62662de72817112a6058aebfd7` |
| 独立回读JSON | `db040842d3aa320b30b6feca5757b60846884ed7adc12d4663c4927a421d0997` |

- 405个原生文件保留原尺寸、mode、raw offset和全部非pixel字节；磁盘DIMG直接解码逐RGBA等于PNG。
- 405个完整raw格与24px真Alpha0包装内区逐RGBA相同，并完整重拼17张选中真实母图；内部388个3px切带没有Alpha≥8，外边无例外。
- raw及包装格完整保留4,464,834个Alpha1..7像素。
- cap原生注册采用Alpha≥8内容框后.96名义scale、尺寸取整及居中LANCZOS；框外2,187,640个低Alpha尾样本不进入native，完整raw/pad仍保留。不能把该操作称为frame整格仿射或native无低Alpha省略。
- 内容框裁切丢失Alpha≥8为0，缩放后原生画布裁失Alpha≥8为0。原24px／48px留白不足及真实Alpha分布逐母图保留。
- 2,731个证据文件SHA引用核验通过。选中17张母图与全部真实历史返回分列，不把选中数当总调用数。

逐成图实际参考清单：[delivery-reference-list.json](E:/work/qqtang-daoist-remake/assets/native-client-ui/cap-extra-v1/delivery-reference-list.json)。

同一冻结清单的只读重放回执：[native-export-check-20261127.json](E:/work/qqtang-daoist-remake/assets/native-client-ui/cap-extra-v1/native-export-check-20261127.json)；SHA `df9fe44974da83b4a457863fb8c6149e0b2d31660d38929ac698d8f27e68649d`。

cap代理实际打开17张接触表的回执：[native-contact-observations-20261127.json](E:/work/qqtang-daoist-remake/assets/native-client-ui/cap-extra-v1/native-contact-observations-20261127.json)；SHA `7bfa42c21d2b2925bbb9ca6221ff542d52e3b409f555ad071617ef0795bc2636`。

本独立检查器未宣称实际打开17张接触表；接触表由cap代理另行实际查看。用户视觉验收、客户端运行、原时序、世界动画与整款完成均保持false。未修改cap目录/exporter、bundle、client或Git。

只读复查：

```powershell
& 'C:\Users\luyua\.codex\runtimes\agent-sprite-forge\Scripts\python.exe' -B scripts/verify-native-cap-extra-readback.py --manifest-sha256 5378ed1cfe8b251cbe28f8a735fb81ae5addfd62662de72817112a6058aebfd7
```

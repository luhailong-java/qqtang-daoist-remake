# 入场/幻影173 独立原生回读

直接struct/Pillow与ZIP/IDX解析，不导入任何项目codec/exporter，不执行原程序。173原生/173独立完整RGBA/173完整raw重拼/8源与原生contact组成核验通过。

冻结manifest SHA：`f18c34cde66ae2f4083de4cb64c652bda2a9f85b2411266ee00dd24b99119e34`。

所有原头、版本、offset、mode和非pixel字节保留；本批无未知尾缀。raw/pad全部RGBA保留；A>=8内容框fit外的低Alpha省略逐项计数，未称整格仿射或背景全A0。

原始A1..7保留：1819670；未进入native内容框的A1..7：358208；A>=8裁失与缩放后裁失均0。

[逐成图实际参考图](E:\work\qqtang-daoist-remake\assets\native-client-ui\entrance-trail-extra-v1\REFERENCE_IMAGES.md)。用户视觉/原时序/世界挂点/客户端运行/整款美术/手游均仍未通过。

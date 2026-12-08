# TTP 配置工具下载（v4）

[下载最新ZIP](https://github.com/wangchuan12137/Time-Space-Long-River/raw/refs/heads/ttp-config-download/downloads/ttp_config_bundle.zip)

2026-12-08更新，ZIP共44631字节。

- TTP_FILE_VERSION=4；旧二进制需重新生成，以后每批需求升级版本。
- mhub_config.h可选；存在时读取其中MHUB_CFG（本次附件27个32位元素），缺失时正常生成配置，config->mhub保持零值。
- TTP_NUMERIC_ARRAY.data恢复void*。MEDL紧凑存为8位数组，用unsigned char*读取；hscom/MHUB紧凑存为32位int数组。
- 未定义额外ttp_u8/ttp_u32，业务字段与计数仍为有符号整数，原始32位数据位模式完整保留。
- 保留BOX/ISR双向索引、cur_node、data_num等功能。
- 附件MHUB全部元素、存在/缺失两种配置、损坏和重复段、原始字极值、严格编译及ASan/UBSan检查通过。
- 包内含源码、原始数据、v4示例二进制、打印结果、格式和使用说明；MinGW、32位设备及内核模块尚未在目标环境实测。

SHA-256：

```text
0f9ac357ec89f501240c3a95a92c528ffb8c6a86a0e76ab0fb9e55f2842a875b
```

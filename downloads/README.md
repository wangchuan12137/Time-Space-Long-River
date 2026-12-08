# TTP 配置工具下载（v3）

[下载最新ZIP](https://github.com/wangchuan12137/Time-Space-Long-River/raw/refs/heads/ttp-config-download/downloads/ttp_config_bundle.zip)

2026-12-08 更新，ZIP共41396字节。

- TTP_FILE_VERSION=3；今后每批需求变更均升级版本，旧二进制需重新生成。
- 删除ttp_u32/ttp_u8，业务字段及循环统一int/ttp_i32，解决有符号/无符号比较问题。
- BOX.isr_index与ISR.box_index互相指向对方数组下标，保留原有index成员含义；双方一一对应由编码和解码校验。
- 原始hscom高位数据仍完整保存，超过INT_MAX的原始字在C中按负数位模式存储、打印为原十六进制值；业务正数和地址宏超限拒绝。
- 数值数组的内存存储统一为int数组，文件仍保留原元素宽度；注意不能沿用旧版紧凑字节区的memcpy方式。
- 已通过-Wsign-compare/-Wformat-signedness严格编译、往返对比、反向索引损坏、原始字极值、4000次损坏输入及ASan/UBSan测试。
- MinGW、32位设备和内核模块尚未在目标环境实测。包内含源码、说明、数据与测试。

SHA-256：

```text
bbb9def75e5d1530c2d7bb4c966aae816f3c6af8c331305c7e36952e38b6d36c
```

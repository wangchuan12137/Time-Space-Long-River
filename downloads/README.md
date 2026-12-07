# TTP 配置工具下载（v2）

[下载最新ZIP](https://github.com/wangchuan12137/Time-Space-Long-River/raw/refs/heads/ttp-config-download/downloads/ttp_config_bundle.zip)

更新日期：2026-12-07。ZIP：38837 字节。

- ISR新增data_num、data、index。TX data_num=len；RX data_num=len×对应输入BOX.slot_num；data与index加载后保持NULL和0。
- 顶层单份MEDL、hscom、宏表、ISR、SLOT、FRAMECOPY和INDEX，删除顶层各类 *_count。宏表内部count表示宏条目数。
- cur_node取自发送BOX的节点index。
- 文件格式升级v2，旧版二进制需用新版脚本重新生成。
- 含全部源码、说明、原始示例、v2二进制及完整打印结果。未提供Makefile。
- 支持64位电脑生成、32位设备加载的可移植编码，不保存原生指针。

已通过原始数组往返对比、4000次损坏输入、ASan/UBSan及cur_node非零/收发顺序不同/稀疏接收round测试。MinGW、32位设备与内核模块尚未在目标环境实测。

SHA-256：

```text
c689463c0106dd25fc44574c6cf66deba809fa502654c5cc90424edad2cb3fde
```

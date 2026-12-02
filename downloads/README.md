# TTP 配置工具下载

[点击下载完整 ZIP 压缩包](https://github.com/wangchuan12137/Time-Space-Long-River/raw/refs/heads/ttp-config-download/downloads/ttp_config_bundle.zip)

压缩包包含公共结构体头文件、Python 序列化工具、MinGW 读取测试程序、Linux 用户态上传及内核模块示例，以及本次原始数据、生成的二进制配置、测试和使用说明。

文件大小：35,938 字节。

电脑端64位、设备端32位：文件采用固定宽度整数、小端序和ISR数组下标，加载时恢复设备自己的指针。

已通过Linux GCC逐项往返测试、截断和越界引用检查，以及4000次损坏输入测试。MinGW、32位设备和内核模块尚未在目标环境实测，详见包内TEST_RESULTS.md。

SHA-256：

```text
5893f29eba964fe078b6b74b82462a0a0df34e9b8ada6bda649bd7cec136b6c7
```

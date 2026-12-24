# TTP 配置工具下载（v5）

[下载最新 ZIP](https://github.com/wangchuan12137/Time-Space-Long-River/raw/refs/heads/ttp-config-download/downloads/ttp_config_bundle.zip)

新增 [`generate_ttp_isr.py`](../generate_ttp_isr.py)，接受一个 input.txt 路径并在同目录生成 output.txt。

```sh
python3 generate_ttp_isr.py 'examples/node1_28(7_4)_input.txt'
```

- output.txt 含 BOX、ISR、每个节点的 ISR 范围，以及 SLOT、FRAMECOPY 和 INDEX。
- BOX 内嵌 node、name 和 slot 数组。BOX 与 ISR 保留双向下标，ISR 省略运行时的 data 和 index。
- 下载包含配套的 C 头文件、序列化和解码工具、示例以及测试。二进制版本为 5，旧二进制需重新生成。v4 源文本仍可读入。
- Linux 64 位 GCC 上的生成、编译和二进制往返测试通过。示例的 SLOT、FRAMECOPY 和 INDEX 与 v4 对比一致。

ZIP 大小为 52607 字节，SHA-256 为 `9ec18279f1a2ad1d63a435141c206b179f04230d1635500ac8d4ddc03cdd4ed2`。

# 复跑这卷底片

四条输入共用同一天。样本中的相机时间是提取后的 ISO 8601 字符串。A 与 B 用了不同偏移量，B 的旧索引有人工校时，C 与校时后的 B 同秒，D 缺少偏移量。[查看样本](photos.json)

在本目录运行：

```sh
python replay.py
```

需要 Python 3.8+、Go 和一个支持 C++17 的编译器。默认以 `g++` 编译，也可用 `CXX` 指定编译器路径。Go 和 C++ 程序在临时目录编译，Python 把同一组数据依次交给它们。`python replay.py --json` 会打印结构化结果。

| 环节 | 实际执行的内容 |
| --- | --- |
| [Python 时间解析](clock.py) | 统一到 UTC，缺失偏移量时留待核对。 |
| [Go 增量合并](merge.go) | 比较冻结所有旧值和保留手改值两种策略，并检查再次导入的结果。 |
| [C++ 排序](timeline.cpp) | 以相反顺序输入同一批已确定时间的记录，对比时间排序和时间加固定 ID 排序。 |

游戏剧情和助手提案是为这次主页设计编写的演练。照片画面取自公开演示图库，游戏时间为构造样本。[画面来源](https://github.com/ttf248/local-gallery/blob/main/docs/media/photo-browse.gif)

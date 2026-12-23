# 共创与维护

先从[第 00 章](docs/00-start/README.md)走一遍，再选择想解决的具体问题。可以贡献更容易理解的题面、反例、错误报告、离线实验或判分解释。

## 贡献材料的许可

请确认你有权按项目的[许可范围](LICENSES/README.md)公开提交的内容。贡献到项目的原创教材、插图和教学数据适用 CC BY-NC-SA 4.0，原创程序和代码示例适用 MIT。一个文件同时含题目和代码时，分别说明两部分的来源。贡献者保留自身的著作权。

引用第三方材料请注明作者、原始链接、版本、许可依据和所做修改，保留必要的版权声明。无法确认再分发权限时，请提供原站链接和获取步骤。请勿将学员作业或个人信息直接放入教学样本。

## 修改前先找对位置

- `docs/` 维护课程与学习路径，`labs/` 放无答案工作纸、离线练习和运行入口，`solutions/` 单独放答案。
- `data/qinghe/` 是问题与数据卡，`data/fixtures/` 是固定回答，`data/manifests/` 保留身份映射。当前章节是公开盲评练习，读者可以查看源材料，无法作为保密测试。
- `src/easy_bench/` 区分通用汇总与章节输入校验。`tests/` 验证对应关系、异常输入和示例输出。
- `references/` 管理出处，`extras/` 放扩展任务，`templates/` 放可复用模板，`projects/` 说明学员作品的展示条件。

每章需要一个实际决策问题、一份固定材料、一种零代码方法、至少一项可复现实验、交付物和带理由的参考答案。首次出现缩写时写清含义。修改标准时要说明新旧差别，保留原始样本及判分依据。

## 第一篇维护

第 01～04 章的题面使用 `data/fixtures/`、`data/qinghe/` 和 `src/easy_bench/scenarios.py`，答案来源是各章 `solutions/章名/judgments.csv`。通用命令行入口在 `src/easy_bench/part1.py`。在 `tools/part1/practice.html` 修改公共界面，之后从根目录运行 `python tools/build_part1.py`，只会重新生成四份 `practice.html` 和四份空白 `worksheet.csv`。个人作业请先另存到 `work/`。运行 `python tools/build_part1.py --check` 可只读核对。第 00 章的独立练习不采用这个生成器。

生成页需能单文件离线工作。原始材料和核对答案都在页内，仅在学员主动核对时显示解析。修改分组、证据或规则时，同步核对读者练习、参考清单及命令行。

## 第二篇维护

第 05～08 章的实验实现位于 `src/easy_bench/part2/`。`common.py` 处理输入输出，`cli.py` 解析参数，`agreement.py`、`metrics.py`、`paired.py`、`replay.py` 依次负责四章。离线页共用第一篇的基础样式与 `tools/part2/frame.html`，每章逻辑在对应的 `labNN.js`。

先检查[输入依赖](data/qinghe/README.md)。运行 `python tools/build_part2.py --check` 只读核对。确实要重建时，运行 `python tools/build_part2.py`，它会写四章网页、第 06 章指标表、第 07 章索引与统计示例、第 08 章四份参考文件。第 08 章环境标记以生成时的 Python 版本为准。其余工作纸、双人模拟原判和人工撰写的答案不自动改动。

修改评分、拒答定义和抽样时分别复算一条手工案例。参考结果由程序生成，单看与样例一致无法验证数学定义。第 08 章如涉及列顺序或元数据，须同时检查恢复目录与一次跑完的文件。

## 第三篇维护

`src/easy_bench/part3/` 下的 `constraints.py`、`reasoning.py`、`coding.py`、`judges.py` 分别处理四类固定实验。`common.py` 使用第二篇的表格工具，`cli.py` 管理四章入口。个人选择与参考实验分别导出。

页面沿用第一篇的基础样式与第二篇的单文件外壳。第三篇的共用作答逻辑在 `tools/part3/practice.js`，每个结果区单独维护。修改任何共用外壳后，按顺序运行 `python tools/build_part1.py --check`、`python tools/build_part2.py --check`、`python tools/build_part3.py --check` 核对影响。

`python tools/build_part3.py` 重建第三篇四个离线页、空白与示范工作纸、11 章固定日志以及按各章运行导出的参考文件。请先另存个人练习。手写的原始材料、参考依据、判定说明与教材需单独复核。严禁将候选输入当作代码动态执行，新增实现需可审阅并配套独立预期。第 12 章修改身份映射或分流协议时，分开复核校准和复核两组。

## 第四篇维护

`src/easy_bench/part4/` 下的 `retrieval.py`、`vision.py`、`agents.py`、`robustness.py` 对应四章。输入和依赖见[数据卡](data/qinghe/README.md)。共用第三篇的审卷逻辑、第二篇的读表和导出。`tools/part4/` 补充实验交互与样式，生成器沿用前三篇的作答界面。

运行 `python tools/build_part4.py --check` 检查。去掉 `--check` 会重建四页、空白和示范卷、实验结果、六张 SVG 与转写。手写的解析、诊断树、风险登记与复盘示范需另行核对。修改共用界面后检查四个生成器。不要编辑生成的页面来修复源问题。

更新检索时保留旧输入的回放，变更图像时检查遮挡版和文字辅助是否相互隔离。工具模拟器只用内存状态。复核三联题时先验证改写等义、条件对照符合预期，再更新判分。

## 第五篇维护

`src/easy_bench/part5/` 的 benchmark、parity、acceptance、capstone 分别负责四个实验。数据来自第 04 章、第 08 章和 `data/fixtures/` 的教学记录，机制对照调用第 15 章模拟器。`tools/part5/` 维护分章交互。第五篇沿用前三篇页面外壳和第四篇部分样式，毕业冻结只在构建第 20 章时插入。

`python tools/build_part5.py --check` 只读核对。去掉 `--check` 会重建练习、工作纸、参考文件与 `solutions/20-capstone/example/`。第 17 章的说明源稿在 `data/qinghe/release17/`，第 19 章的需求源稿在 `data/fixtures/19-eval-prd.md`。毕业作品八份源稿、独立复算脚本和盲评说明在 `projects/graduation/`。独立脚本在导出的作品包内运行。生成前另存个人作业。

改动门槛时同步检查题面、解析、示例报告和答辩。修改共用模板要检查五个生成器。仅框架选修使用[独立环境](extras/harness18.md)，不要把依赖变为核心课程的前置条件。

## 提交前复核

1. 在仓库根目录运行 `python -m unittest discover -s tests -v`。核心检查不访问网络。
2. 按[浏览器检查单](tests/README.md)用两套工作纸分别操作。调整输入后，一并修改程序用数据、正文纸笔版、离线页的嵌入材料、CSV 和答案。
3. 由一位没看答案的读者试做。记录耗时、最难理解的步骤和可复现证据。缺少独立复核时明确标注。
4. 检查出处、署名和隐私。不要提交私人聊天记录、令牌、未授权题库、个人作业或真实系统运行数据。注明 AI 辅助的范围和人工复核方式。

报告问题请给出章节、套号、题号、操作步骤、观察结果、预期及依据。评分争议请同时说明可接受的替代判法。

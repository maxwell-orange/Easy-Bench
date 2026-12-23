# 第 18 章选修 · 实跑 lm-eval 0.4.10

[实验手册](../labs/18-parity/README.md) · [适配器](harness18.py) · [固定版本说明](https://pypi.org/project/lm-eval/0.4.10/)

在仓库根目录创建独立环境。安装会从软件包源下载框架及依赖，需预留本地空间。无需配置任何密钥。这里固定实测的框架与数据包版本，未锁定全部传递依赖。Windows PowerShell 可运行以下命令。

```powershell
py -3.12 -m venv work/lm18
.\work\lm18\Scripts\python.exe -m pip install "lm-eval==0.4.10" "datasets==5.2.0"
.\work\lm18\Scripts\python.exe -B extras/harness18.py
```

其他系统用 Python 3.12 建立同名环境，解释器换成 `work/lm18/bin/python`。程序在导入框架前启用 Hugging Face 离线模式。全部数据由本地表格构造，不发送提示，不加载外部模型或远程数据集。运行时框架可能显示进度条与配置提示。

**复核**　依次看到 A 18 / 20、B 17 / 20 且逐题一致。脚本按题号查全部 40 个分值，并验证两个均值。框架读取的是原始输出，跳过故意设置的错误解析和旧记分。若出现版本不符，检查同一解释器的 `-m pip show lm-eval datasets`。若提示找不到键，检查准确的原始提示、空格和换行，不要用模糊匹配补齐。

这是固定回答在框架中的复算。进度条上的速度是内存查表速度，不能替换教材模拟耗时或当作推理吞吐。

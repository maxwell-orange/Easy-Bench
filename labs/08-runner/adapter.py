"""选修 · 将调用边界与评分分开。只运行本地模拟函数，不发送网络请求。"""
import argparse
import json
from pathlib import Path

REQUESTS = ("只用两位数字写出普通书的续借天数。", "周一是否开放？")


def simulate(prompt):
    """模拟接口。计量单位是字符，不是 tokens 或真实价格。"""
    return "14" if "续借" in prompt else "周一闭馆。"


def collect(generate, prompts, max_calls, char_budget):
    prompts = tuple(prompts)
    if not prompts or len(prompts) > max_calls or sum(map(len, prompts)) > char_budget:
        raise ValueError("预计请求数或输入字符超出上限，未调用")
    records = []
    for i, prompt in enumerate(prompts, 1):
        reply = generate(prompt)
        records.append(dict(id=i, prompt=prompt, reply=reply, input_chars=len(prompt),
                            output_chars=len(reply)))
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-calls", type=int, default=2)
    parser.add_argument("--input-budget", type=int, default=64)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    print(f"预计 {len(REQUESTS)} 次调用，{sum(map(len, REQUESTS))} 个输入字符，仅教学模拟。")
    try:
        if args.out and args.out.exists():
            parser.error("请使用新的输出文件")
        events = collect(simulate, REQUESTS, args.max_calls, args.input_budget)
        result = json.dumps(dict(mode="simulation", calls=len(events), records=events),
                            ensure_ascii=False, indent=2)
        if args.out:
            args.out.parent.mkdir(exist_ok=True, parents=True)
            with args.out.open("x", encoding="utf-8") as stream:
                stream.write(result + "\n")
        print(result)
    except (OSError, ValueError) as err:
        parser.error(str(err))

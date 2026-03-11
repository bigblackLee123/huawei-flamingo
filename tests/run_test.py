#!/usr/bin/env python3
"""
统一测试入口

用法:
  # 用配置文件运行
  python run_test.py --config configs/salami_basic.yaml

  # 快速运行（命令行指定参数）
  python run_test.py --dataset salami --prompt salami_structure_basic --max 5

  # 列出可用的 prompt 模板
  python run_test.py --list-templates

  # 列出数据集可用样本
  python run_test.py --list-samples salami

  # 对已有结果补跑评估（不重新提交音频）
  python run_test.py --evaluate results/salami_salami_structure_basic
  python run_test.py --evaluate results/salami_salami_structure_basic --evaluator rule_based
  python run_test.py --evaluate results/salami_salami_structure_basic --evaluator minimax --dataset salami

  # 生成示例配置文件
  python run_test.py --init-configs
"""

import asyncio
import argparse
import json
import sys
from pathlib import Path

# 让 framework 包可以被导入
sys.path.insert(0, str(Path(__file__).parent))

from framework.test_config import TestConfig, create_example_configs
from framework.test_engine import TestEngine
from framework.prompt_templates import list_templates
from framework.dataset_adapters import get_adapter, ADAPTERS


from framework.browser_engine import BrowserEngine


PROJECT_ROOT = Path(__file__).parent.parent  # data_collect/


def cmd_evaluate(args):
    """对已有结果目录补跑评估（不重新提交音频）"""
    results_dir = Path(args.evaluate)
    if not results_dir.exists():
        print(f"❌ 结果目录不存在: {results_dir}")
        return

    evaluator_name = args.evaluator
    dataset_override = args.dataset

    from framework.evaluators import get_evaluator
    evaluator = get_evaluator(evaluator_name)

    # 收集所有样本子目录（包含 model_response.json 和 annotation.json 的目录）
    sample_dirs = []
    for d in sorted(results_dir.iterdir()):
        if d.is_dir() and (d / "model_response.json").exists() and (d / "annotation.json").exists():
            sample_dirs.append(d)

    if not sample_dirs:
        print(f"❌ 在 {results_dir} 下未找到包含 model_response.json 和 annotation.json 的样本目录")
        return

    print(f"{'=' * 60}")
    print(f"评估模式")
    print(f"结果目录: {results_dir}")
    print(f"评估器: {evaluator_name}")
    print(f"样本数: {len(sample_dirs)}")
    print(f"{'=' * 60}")

    async def _run_evaluate():
        scores = []
        evaluated = 0
        skipped = 0

        for i, sd in enumerate(sample_dirs):
            with open(sd / "model_response.json", encoding="utf-8") as f:
                resp_data = json.load(f)
            with open(sd / "annotation.json", encoding="utf-8") as f:
                anno_data = json.load(f)

            model_response = resp_data.get("response")
            if not model_response:
                print(f"  [{i+1}/{len(sample_dirs)}] {sd.name} - ⚠️ 无模型响应，跳过")
                skipped += 1
                continue

            ground_truth = anno_data.get("ground_truth", {})
            prompt = resp_data.get("prompt", "")
            dataset = dataset_override or anno_data.get("dataset", "unknown")

            print(f"  [{i+1}/{len(sample_dirs)}] {sd.name} 评估中...")
            analysis = await evaluator.evaluate(model_response, ground_truth, prompt, dataset)

            score = analysis.get("overall_score")
            if score is not None:
                scores.append(score)
                print(f"    评分: {score}/10")
            else:
                print(f"    评分: N/A")

            # 保存 analysis.json
            with open(sd / "analysis.json", "w", encoding="utf-8") as f:
                json.dump({
                    "sample_id": resp_data.get("sample_id"),
                    "analysis": analysis,
                    "evaluator": evaluator_name,
                }, f, indent=2, ensure_ascii=False)
            evaluated += 1

        # 汇总
        print(f"\n{'=' * 60}")
        print(f"评估完成")
        print(f"  总样本: {len(sample_dirs)}")
        print(f"  已评估: {evaluated}")
        print(f"  跳过(无响应): {skipped}")
        if scores:
            avg = round(sum(scores) / len(scores), 2)
            print(f"  平均评分: {avg}/10")
            print(f"  最高: {max(scores)}/10  最低: {min(scores)}/10")
        print(f"{'=' * 60}")

        # 保存评估汇总
        eval_summary = {
            "evaluate_mode": True,
            "results_dir": str(results_dir),
            "evaluator": evaluator_name,
            "total_samples": len(sample_dirs),
            "evaluated": evaluated,
            "skipped": skipped,
            "average_score": round(sum(scores) / len(scores), 2) if scores else None,
            "max_score": max(scores) if scores else None,
            "min_score": min(scores) if scores else None,
            "scores": scores,
            "timestamp": __import__("time").strftime("%Y-%m-%d %H:%M:%S"),
        }
        with open(results_dir / "eval_summary.json", "w", encoding="utf-8") as f:
            json.dump(eval_summary, f, indent=2, ensure_ascii=False)
        print(f"\n评估汇总保存到: {results_dir / 'eval_summary.json'}")

    asyncio.run(_run_evaluate())


def cmd_login(args):
    """打开浏览器登录 HuggingFace"""
    element_config_path = PROJECT_ROOT / "tests" / "pilot" / "element_config.json"
    with open(element_config_path) as f:
        element_config = json.load(f)

    async def _login():
        async with BrowserEngine(element_config) as browser:
            await browser.login_interactive()

    asyncio.run(_login())


def cmd_run_config(args):
    """从配置文件运行"""
    config_path = Path(args.config)
    if config_path.suffix in (".yaml", ".yml"):
        config = TestConfig.from_yaml(config_path)
    else:
        config = TestConfig.from_json(config_path)

    engine = TestEngine(config, PROJECT_ROOT)
    asyncio.run(engine.run())


def cmd_run_quick(args):
    """快速运行（命令行参数）"""
    config = TestConfig(
        name=args.name or f"{args.dataset}_{args.prompt}",
        description=f"Quick run: {args.dataset} with {args.prompt}",
        dataset=args.dataset,
        prompt_template=args.prompt,
        custom_prompt=args.custom_prompt,
        max_samples=args.max,
        evaluator=args.evaluator,
        headless=args.headless,
        wait_timeout=args.timeout,
        save_audio=args.save_audio,
    )

    engine = TestEngine(config, PROJECT_ROOT)
    asyncio.run(engine.run())

def cmd_list_templates(args):
    """列出所有 prompt 模板"""
    templates = list_templates()
    print(f"可用的 Prompt 模板 ({len(templates)} 个):\n")
    for name, info in templates.items():
        print(f"  {name}")
        # 显示模板前两行
        lines = info["template"].strip().split("\n")
        preview = lines[0][:80]
        print(f"    {preview}...")
        if info["variables"]:
            vars_str = ", ".join(f"${k}" for k in info["variables"])
            print(f"    变量: {vars_str}")
        print()


def cmd_list_samples(args):
    """列出数据集可用样本"""
    dataset_name = args.dataset_name
    adapter = get_adapter(dataset_name, PROJECT_ROOT / "datasets")
    samples = adapter.get_available_samples()

    print(f"{dataset_name} 数据集: {len(samples)} 个可用样本\n")

    # 按类别分组显示
    groups = {}
    for s in samples:
        # 尝试按 style/genre 分组
        group_key = s.get("style") or s.get("genre") or "all"
        groups.setdefault(group_key, []).append(s)

    for group, items in sorted(groups.items()):
        print(f"  {group}: {len(items)} 个")
        # 显示前 3 个
        for item in items[:3]:
            print(f"    - {item['id']}")
        if len(items) > 3:
            print(f"    ... 还有 {len(items) - 3} 个")
    print()


def cmd_init_configs(args):
    """生成示例配置文件"""
    config_dir = Path(__file__).parent / "configs"
    create_example_configs(config_dir)


def main():
    parser = argparse.ArgumentParser(
        description="Music Flamingo 统一测试框架",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python run_test.py --config configs/salami_basic.yaml
  python run_test.py --dataset salami --prompt salami_structure_basic --max 5
  python run_test.py --dataset ballroom --prompt ballroom_bpm_basic --max 10 --evaluator rule_based
  python run_test.py --evaluate results/salami_salami_structure_basic
  python run_test.py --evaluate results/salami_salami_structure_basic --evaluator minimax --dataset salami
  python run_test.py --list-templates
  python run_test.py --list-samples salami
  python run_test.py --init-configs
        """,
    )

    # 模式选择
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--config", type=str, help="配置文件路径 (YAML/JSON)")
    mode.add_argument("--login", action="store_true", help="打开浏览器登录 HuggingFace（只需一次）")
    mode.add_argument("--list-templates", action="store_true", help="列出可用的 prompt 模板")
    mode.add_argument("--list-samples", type=str, metavar="DATASET", dest="dataset_name", help="列出数据集可用样本")
    mode.add_argument("--evaluate", type=str, metavar="RESULTS_DIR", help="对已有结果目录补跑评估（不重新提交音频）")
    mode.add_argument("--init-configs", action="store_true", help="生成示例配置文件")

    # 快速运行参数
    quick = parser.add_argument_group("快速运行参数")
    quick.add_argument("--dataset", type=str, choices=list(ADAPTERS.keys()), help="数据集名称")
    quick.add_argument("--prompt", type=str, help="Prompt 模板名称")
    quick.add_argument("--custom-prompt", type=str, help="自定义 prompt（覆盖模板）")
    quick.add_argument("--max", type=int, default=5, help="最大样本数 (默认 5)")
    quick.add_argument("--name", type=str, help="测试名称")
    quick.add_argument("--evaluator", type=str, default="minimax", choices=["minimax", "rule_based", "manual"], help="评估器")
    quick.add_argument("--headless", action="store_true", help="无头模式")
    quick.add_argument("--timeout", type=int, default=180, help="等待超时(秒)")
    quick.add_argument("--save-audio", action="store_true", help="保存音频文件到结果目录")

    args = parser.parse_args()

    if args.config:
        cmd_run_config(args)
    elif args.login:
        cmd_login(args)
    elif args.list_templates:
        cmd_list_templates(args)
    elif args.dataset_name:
        cmd_list_samples(args)
    elif args.init_configs:
        cmd_init_configs(args)
    elif hasattr(args, 'evaluate') and args.evaluate:
        cmd_evaluate(args)
    elif args.dataset and args.prompt:
        cmd_run_quick(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

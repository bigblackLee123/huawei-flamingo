#!/usr/bin/env python3
"""
测试引擎 - 串联数据集、prompt、浏览器、评估的核心流程
"""

import asyncio
import json
import time
from pathlib import Path
from typing import Dict, Any, List, Optional

from .test_config import TestConfig
from .dataset_adapters import get_adapter
from .prompt_templates import generate_prompt, get_template
from .browser_engine import BrowserEngine
from .evaluators import get_evaluator


class TestEngine:
    """统一测试引擎"""

    def __init__(self, config: TestConfig, project_root: Path):
        self.config = config
        self.project_root = project_root
        self.datasets_root = project_root / "datasets"
        self.results_root = project_root / self.config.output_dir

        # 加载页面元素配置
        element_config_path = project_root / "tests" / "pilot" / "element_config.json"
        with open(element_config_path) as f:
            self.element_config = json.load(f)

        # 初始化组件
        self.adapter = get_adapter(config.dataset, self.datasets_root)
        self.evaluator = get_evaluator(config.evaluator)

    def _get_samples(self) -> List[Dict[str, Any]]:
        """获取要测试的样本列表"""
        samples = self.adapter.get_available_samples()

        # 按 ID 过滤
        if self.config.sample_ids:
            id_set = set(self.config.sample_ids)
            samples = [s for s in samples if s["id"] in id_set]

        # 按条件过滤
        if self.config.sample_filter:
            for key, value in self.config.sample_filter.items():
                samples = [s for s in samples if s.get(key) == value]

        # 限制数量
        if self.config.max_samples:
            samples = samples[: self.config.max_samples]

        return samples

    def _build_prompt(self, ground_truth: Dict[str, Any]) -> str:
        """根据配置生成 prompt"""
        if self.config.custom_prompt:
            return self.config.custom_prompt
        return generate_prompt(
            self.config.prompt_template,
            ground_truth=ground_truth,
            **self.config.prompt_variables,
        )

    def _result_dir(self, sample: Dict[str, Any]) -> Path:
        """每个样本的结果目录"""
        run_name = self.config.name
        sample_id = sample["id"]
        d = self.results_root / run_name / f"{self.config.dataset}_{sample_id}"
        d.mkdir(parents=True, exist_ok=True)
        return d

    async def run(self) -> Dict[str, Any]:
        """运行完整测试流程"""
        samples = self._get_samples()
        if not samples:
            print("❌ 没有可用的测试样本")
            return {"error": "no samples"}

        print(f"{'=' * 60}")
        print(f"测试: {self.config.name}")
        print(f"数据集: {self.config.dataset} | 样本数: {len(samples)}")
        print(f"Prompt 模板: {self.config.prompt_template}")
        print(f"评估器: {self.config.evaluator}")
        print(f"{'=' * 60}")

        all_results = []
        screenshots_dir = self.results_root / self.config.name / "screenshots"
        screenshots_dir.mkdir(parents=True, exist_ok=True)

        async with BrowserEngine(self.element_config, headless=self.config.headless) as browser:
            for i, sample in enumerate(samples):
                sid = sample["id"]
                print(f"\n[{i+1}/{len(samples)}] {self.config.dataset} #{sid}")

                # 1. 加载标注
                annotation = self.adapter.load_annotation(sid)
                if not annotation:
                    print(f"  ⚠️ 无标注，跳过")
                    continue

                ground_truth = self.adapter.extract_ground_truth(annotation)

                # 2. 获取音频路径
                audio_path = self.adapter.get_audio_path(sid)
                if not audio_path:
                    # 对于某些样本可能在 sample 里
                    audio_path = sample.get("audio_path")
                if not audio_path or not Path(audio_path).exists():
                    print(f"  ⚠️ 无音频文件，跳过")
                    continue

                # 3. 生成 prompt
                prompt = self._build_prompt(ground_truth)

                # 4. 提交到模型
                screenshot_path = str(screenshots_dir / f"{self.config.dataset}_{sid}.png") if self.config.save_screenshots else None
                browser_result = await browser.submit_audio(
                    audio_path=str(audio_path),
                    prompt=prompt,
                    wait_timeout=self.config.wait_timeout,
                    screenshot_path=screenshot_path,
                )

                model_response = browser_result["response"]
                if model_response:
                    print(f"  ✓ 收到响应 ({browser_result['wait_time']}s)")
                else:
                    print(f"  ✗ {browser_result['error']}")

                # 5. 评估
                analysis = None
                if model_response and self.config.evaluator != "manual":
                    print(f"  评估中...")
                    analysis = await self.evaluator.evaluate(
                        model_response, ground_truth, prompt, self.config.dataset
                    )
                    score = analysis.get("overall_score", "?")
                    print(f"  评分: {score}/10")

                # 6. 保存结果
                result = {
                    "sample_id": sid,
                    "dataset": self.config.dataset,
                    "prompt": prompt,
                    "ground_truth": ground_truth,
                    "model_response": model_response,
                    "wait_time": browser_result["wait_time"],
                    "success": browser_result["success"],
                    "analysis": analysis,
                    "audio_path": str(audio_path),
                }
                all_results.append(result)
                self._save_sample_result(sample, result)

        # 7. 汇总
        summary = self._build_summary(all_results)
        self._save_summary(summary)
        self._print_summary(summary)
        return summary

    def _save_sample_result(self, sample: Dict[str, Any], result: Dict[str, Any]):
        """保存单个样本的结果"""
        import shutil
        
        d = self._result_dir(sample)

        with open(d / "annotation.json", "w", encoding="utf-8") as f:
            json.dump({
                "sample_id": result["sample_id"],
                "dataset": result["dataset"],
                "ground_truth": result["ground_truth"],
            }, f, indent=2, ensure_ascii=False)

        with open(d / "model_response.json", "w", encoding="utf-8") as f:
            json.dump({
                "sample_id": result["sample_id"],
                "prompt": result["prompt"],
                "response": result["model_response"],
                "wait_time": result["wait_time"],
                "success": result["success"],
            }, f, indent=2, ensure_ascii=False)

        if result["analysis"]:
            with open(d / "analysis.json", "w", encoding="utf-8") as f:
                json.dump({
                    "sample_id": result["sample_id"],
                    "analysis": result["analysis"],
                    "evaluator": self.config.evaluator,
                }, f, indent=2, ensure_ascii=False)

        # 复制音频文件到结果目录
        if self.config.save_audio and result.get("audio_path"):
            audio_src = Path(result["audio_path"])
            if audio_src.exists():
                audio_dst = d / audio_src.name
                try:
                    shutil.copy2(audio_src, audio_dst)
                    print(f"  ✓ 音频已复制: {audio_dst.name}")
                except Exception as e:
                    print(f"  ⚠️ 音频复制失败: {e}")

    def _build_summary(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """汇总所有结果"""
        successful = [r for r in results if r["success"]]
        analyzed = [r for r in results if r.get("analysis")]

        scores = [
            r["analysis"]["overall_score"]
            for r in analyzed
            if r["analysis"].get("overall_score") is not None
        ]

        return {
            "test_name": self.config.name,
            "dataset": self.config.dataset,
            "prompt_template": self.config.prompt_template,
            "evaluator": self.config.evaluator,
            "total_samples": len(results),
            "successful_responses": len(successful),
            "analyzed": len(analyzed),
            "average_score": round(sum(scores) / len(scores), 2) if scores else None,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "config": self.config.to_dict(),
            "results": results,
        }

    def _save_summary(self, summary: Dict[str, Any]):
        """保存汇总结果"""
        out_dir = self.results_root / self.config.name
        out_dir.mkdir(parents=True, exist_ok=True)
        with open(out_dir / "summary.json", "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        print(f"\n汇总保存到: {out_dir / 'summary.json'}")

    def _print_summary(self, summary: Dict[str, Any]):
        """打印汇总"""
        print(f"\n{'=' * 60}")
        print(f"测试完成: {summary['test_name']}")
        print(f"  样本: {summary['total_samples']}")
        print(f"  成功响应: {summary['successful_responses']}")
        print(f"  已评估: {summary['analyzed']}")
        if summary["average_score"] is not None:
            print(f"  平均评分: {summary['average_score']}/10")
        print(f"{'=' * 60}")

#!/usr/bin/env python3
"""
Step 4: 用 MiniMax API 分析 Ballroom BPM 和拍号预测准确度
"""

import asyncio
import json
import os
import re
import httpx
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent.parent / ".env")

MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY", "")
MINIMAX_GROUP_ID = os.getenv("MINIMAX_GROUP_ID", "")
MINIMAX_API_URL = f"https://api.minimax.chat/v1/text/chatcompletion_v2"

RESULTS_DIR = Path(__file__).parent.parent.parent / "results"


def build_analysis_prompt(result: dict) -> str:
    """构造 BPM 和拍号分析的 prompt"""
    gt = result["ground_truth"]
    model_resp = result.get("model_response", "(无响应)")
    
    prompt = f"""你是一个音乐信息检索（MIR）领域的评估专家。

下面是一首舞曲的 **人工标注**（来自 Ballroom 数据集）和 **模型预测**（来自 Music Flamingo）。
请对比分析 BPM 和拍号的预测准确度。

## 人工标注（Ground Truth）

- BPM: {gt['bpm']}
- 拍号: {gt['time_signature']} ({gt['beats_per_bar']} 拍)
- 总拍数: {gt['total_beats']}
- 时长: {gt['duration']:.1f}s

## 模型预测（Music Flamingo 响应）

{model_resp}

## 请按以下格式输出 JSON（不要输出其他内容）：

{{
  "predicted_bpm": 模型预测的BPM数值或null,
  "predicted_time_signature": "模型预测的拍号(如3/4或4/4)"或null,
  "bpm_error": BPM误差(预测-标注)或null,
  "bpm_error_percent": BPM误差百分比或null,
  "bpm_accuracy": "accurate(<5误差)/close(5-10)/poor(>10)/none(未给出)",
  "time_signature_correct": true/false/null,
  "rhythm_description": "模型对节奏的描述(steady/variable等)"或null,
  "overall_score": 0-10,
  "summary": "一句话总结评估结果"
}}

注意：
- 如果模型未给出 BPM，predicted_bpm 为 null
- BPM 误差在 ±5 以内算 accurate，±10 以内算 close
- 3拍(3/4)是华尔兹类，4拍(4/4)是其他舞曲"""
    return prompt


async def call_minimax(prompt: str) -> dict | None:
    """调用 MiniMax API"""
    if not MINIMAX_API_KEY:
        print("  ❌ 未配置 MINIMAX_API_KEY")
        return None
    
    headers = {
        "Authorization": f"Bearer {MINIMAX_API_KEY}",
        "Content-Type": "application/json",
    }
    
    payload = {
        "model": "MiniMax-Text-01",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1,
        "max_tokens": 1024,
    }
    
    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(MINIMAX_API_URL, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
    
    try:
        text = data["choices"][0]["message"]["content"]
        text = text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            text = text.rsplit("```", 1)[0]
        return json.loads(text.strip())
    except (KeyError, IndexError, json.JSONDecodeError) as e:
        print(f"  ⚠️ 解析 MiniMax 响应失败: {e}")
        return None


async def analyze_one(result_file: Path) -> dict | None:
    """分析单个结果文件"""
    with open(result_file, encoding="utf-8") as f:
        result = json.load(f)
    
    basename = result.get("basename", "?")
    style = result.get("style", "?")
    print(f"\n--- 分析 {style} / {basename} ---")
    
    if not result.get("model_response"):
        print("  ⚠️ 无模型响应，跳过")
        return None
    
    gt = result["ground_truth"]
    print(f"  标注 BPM: {gt['bpm']}, 拍号: {gt['time_signature']}")
    print(f"  响应: {result['model_response'][:100]}...")
    
    # 确保 ballroom_X 文件夹存在
    ballroom_dir = RESULTS_DIR / f"ballroom_{basename}"
    ballroom_dir.mkdir(exist_ok=True)
    
    # 写标注
    with open(ballroom_dir / "annotation.json", "w", encoding="utf-8") as f:
        json.dump({
            "basename": basename,
            "style": style,
            "ground_truth": gt,
            "source": "Ballroom dataset"
        }, f, indent=2, ensure_ascii=False)
    
    # 写模型响应
    with open(ballroom_dir / "model_response.json", "w", encoding="utf-8") as f:
        json.dump({
            "basename": basename,
            "prompt": result.get("prompt", ""),
            "response": result.get("model_response", ""),
            "wait_time": result.get("wait_time", 0),
            "success": result.get("success", False)
        }, f, indent=2, ensure_ascii=False)
    
    # 写完整结果
    with open(ballroom_dir / "full_result.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    # 调 MiniMax 做分析
    prompt = build_analysis_prompt(result)
    analysis = await call_minimax(prompt)
    
    if analysis:
        print(f"  ✓ 评分: {analysis.get('overall_score', '?')}/10")
        print(f"  预测 BPM: {analysis.get('predicted_bpm', '?')}")
        print(f"  BPM 误差: {analysis.get('bpm_error', '?')}")
        print(f"  BPM 准确度: {analysis.get('bpm_accuracy', '?')}")
        print(f"  拍号正确: {analysis.get('time_signature_correct', '?')}")
        print(f"  总结: {analysis.get('summary', '')}")
        
        # 写分析结果
        with open(ballroom_dir / "analysis.json", "w", encoding="utf-8") as f:
            json.dump({
                "basename": basename,
                "style": style,
                "analysis": analysis,
                "analyzer": "MiniMax API"
            }, f, indent=2, ensure_ascii=False)
        print(f"  保存到: {ballroom_dir}/")
    
    return {
        "basename": basename,
        "style": style,
        "analysis": analysis,
    }


async def main():
    print("=" * 60)
    print("Step 4: Ballroom BPM 分析")
    print("=" * 60)
    
    if not MINIMAX_API_KEY:
        print("\n❌ 未配置 MINIMAX_API_KEY")
        print("请在 data_collect/.env 中设置")
        return
    
    # 查找 step3 的结果文件（兼容新旧格式）
    result_files = []
    
    # 新格式: ballroom_X/full_result.json
    for d in sorted(RESULTS_DIR.glob("ballroom_*")):
        if d.is_dir():
            full_result = d / "full_result.json"
            if full_result.exists():
                result_files.append(full_result)
    
    # 旧格式: ballroom_X_result.json
    for f in sorted(RESULTS_DIR.glob("ballroom_*_result.json")):
        if f.is_file():
            result_files.append(f)
    
    if not result_files:
        print("\n❌ 没有找到 step3 的结果文件")
        print("  请先运行 step3_ballroom_test.py")
        return
    
    print(f"\n找到 {len(result_files)} 个结果文件")
    
    all_analyses = []
    for rf in result_files:
        result = await analyze_one(rf)
        if result and result["analysis"]:
            all_analyses.append(result)
    
    if not all_analyses:
        print("\n⚠️ 没有成功的分析结果")
        return
    
    # 汇总
    scores = [a["analysis"]["overall_score"] for a in all_analyses if a["analysis"].get("overall_score") is not None]
    avg_score = sum(scores) / len(scores) if scores else 0
    
    # BPM 误差统计
    bpm_errors = [abs(a["analysis"]["bpm_error"]) for a in all_analyses if a["analysis"].get("bpm_error") is not None]
    avg_bpm_error = sum(bpm_errors) / len(bpm_errors) if bpm_errors else 0
    
    # 拍号准确率
    time_sig_correct = sum(1 for a in all_analyses if a["analysis"].get("time_signature_correct") == True)
    time_sig_total = sum(1 for a in all_analyses if a["analysis"].get("time_signature_correct") is not None)
    time_sig_acc = time_sig_correct / time_sig_total if time_sig_total > 0 else 0
    
    summary = {
        "total_analyzed": len(all_analyses),
        "average_score": round(avg_score, 2),
        "average_bpm_error": round(avg_bpm_error, 1),
        "time_signature_accuracy": round(time_sig_acc * 100, 1),
        "individual_results": all_analyses,
    }
    
    out_path = RESULTS_DIR / "step4_ballroom_summary.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'=' * 60}")
    print(f"分析完成")
    print(f"  分析数量: {len(all_analyses)}")
    print(f"  平均评分: {avg_score:.1f}/10")
    print(f"  平均 BPM 误差: {avg_bpm_error:.1f}")
    print(f"  拍号准确率: {time_sig_acc * 100:.1f}%")
    print(f"  结果保存: {out_path}")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n中断")
    except Exception as e:
        print(f"\n❌ {e}")
        import traceback
        traceback.print_exc()

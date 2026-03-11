#!/usr/bin/env python3
"""
Step 4: 用 MiniMax API 分析 Music Flamingo 响应与 SALAMI 标注的匹配度
读取 step3 的结果，调用 MiniMax 做结构化对比分析
"""

import asyncio
import json
import os
import httpx
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent.parent / ".env")

MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY", "")
MINIMAX_GROUP_ID = os.getenv("MINIMAX_GROUP_ID", "")
MINIMAX_API_URL = f"https://api.minimax.chat/v1/text/chatcompletion_v2"

# 统一结果目录：data_collect/results/
RESULTS_DIR = Path(__file__).parent.parent.parent / "results"


def build_analysis_prompt(result: dict) -> str:
    """构造让 MiniMax 做对比分析的 prompt，包含时间点对比"""
    gt = result["ground_truth"]
    seq = " → ".join(gt["section_sequence"])
    counts = gt["section_counts"]
    timed = "\n".join(
        f"  {s['time']:>6.1f}s  {s['label']}" for s in gt["sections_with_time"]
    )
    model_resp = result.get("model_response", "(无响应)")

    prompt = f"""你是一个音乐信息检索（MIR）领域的评估专家。

下面是一首歌曲的 **人工标注**（来自 SALAMI 数据集）和 **模型预测**（来自 Music Flamingo）。
请对比分析两者，重点关注：
1. 段落类型是否识别正确
2. 段落顺序是否一致
3. 时间点是否接近（如果模型给出了时间估计）

## 人工标注（Ground Truth）

段落顺序: {seq}
段落统计: {json.dumps(counts, ensure_ascii=False)}

带时间戳的标注:
{timed}

## 模型预测（Music Flamingo 响应）

{model_resp}

## 请按以下格式输出 JSON（不要输出其他内容）：

{{
  "sections_detected": ["模型提到的段落类型列表，如 Intro, Verse, Chorus 等"],
  "sections_missed": ["标注中有但模型未提到的段落类型"],
  "sections_extra": ["模型提到但标注中没有的段落类型"],
  "order_correct": true/false,
  "time_comparisons": [
    {{
      "section": "段落名",
      "ground_truth_time": 标注时间(秒),
      "predicted_time": 模型预测时间(秒)或null,
      "difference": 差值(秒)或null
    }}
  ],
  "avg_time_error": 平均时间误差(秒)或null,
  "time_estimation_quality": "accurate(<5s误差)/approximate(5-15s)/poor(>15s)/none(未给时间)",
  "detail_level": "high/medium/low",
  "overall_score": 0-10,
  "summary": "一句话总结评估结果"
}}"""
    return prompt


async def call_minimax(prompt: str) -> dict | None:
    """调用 MiniMax API"""
    if not MINIMAX_API_KEY:
        print("  ❌ 未配置 MINIMAX_API_KEY，请在 .env 中设置")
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

    # 提取回复文本
    try:
        text = data["choices"][0]["message"]["content"]
        # 尝试解析 JSON
        # 去掉可能的 markdown 代码块
        text = text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            text = text.rsplit("```", 1)[0]
        return json.loads(text.strip())
    except (KeyError, IndexError, json.JSONDecodeError) as e:
        print(f"  ⚠️ 解析 MiniMax 响应失败: {e}")
        print(f"  原始响应: {data}")
        return None


async def analyze_one(result_file: Path) -> dict | None:
    """分析单个结果文件"""
    with open(result_file, encoding="utf-8") as f:
        result = json.load(f)

    sid = result.get("salami_id", "?")
    print(f"\n--- 分析 SALAMI #{sid} ---")

    if not result.get("model_response"):
        print("  ⚠️ 无模型响应，跳过")
        return None

    gt = result["ground_truth"]
    print(f"  标注: {' → '.join(gt['section_sequence'])}")
    print(f"  响应: {result['model_response'][:100]}...")

    # 确保 salami_X 文件夹存在，把三个文件都写进去
    salami_dir = RESULTS_DIR / f"salami_{sid}"
    salami_dir.mkdir(exist_ok=True)

    # 写标注
    with open(salami_dir / "annotation.json", "w", encoding="utf-8") as f:
        json.dump({
            "salami_id": sid,
            "ground_truth": gt,
            "source": "SALAMI dataset"
        }, f, indent=2, ensure_ascii=False)

    # 写模型响应
    with open(salami_dir / "model_response.json", "w", encoding="utf-8") as f:
        json.dump({
            "salami_id": sid,
            "prompt": result.get("prompt", ""),
            "response": result.get("model_response", ""),
            "wait_time": result.get("wait_time", 0),
            "success": result.get("success", False)
        }, f, indent=2, ensure_ascii=False)

    # 写完整结果
    with open(salami_dir / "full_result.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    # 调 MiniMax 做分析
    prompt = build_analysis_prompt(result)
    analysis = await call_minimax(prompt)

    if analysis:
        print(f"  ✓ 评分: {analysis.get('overall_score', '?')}/10")
        print(f"  检测到: {analysis.get('sections_detected', [])}")
        print(f"  遗漏: {analysis.get('sections_missed', [])}")
        print(f"  总结: {analysis.get('summary', '')}")
        
        # 写分析结果
        with open(salami_dir / "analysis.json", "w", encoding="utf-8") as f:
            json.dump({
                "salami_id": sid,
                "analysis": analysis,
                "analyzer": "MiniMax API"
            }, f, indent=2, ensure_ascii=False)
        print(f"  保存到: {salami_dir}/")

    return {
        "salami_id": sid,
        "analysis": analysis,
    }


async def main():
    print("=" * 60)
    print("Step 4: MiniMax 对比分析")
    print("=" * 60)

    if not MINIMAX_API_KEY:
        print("\n❌ 未配置 MINIMAX_API_KEY")
        print("请在 data_collect/.env 中设置:")
        print("  MINIMAX_API_KEY=your_key_here")
        print("  MINIMAX_GROUP_ID=your_group_id_here")
        return

    # 查找 step3 的结果文件（兼容新旧两种格式）
    result_files = []
    
    # 新格式: salami_X/full_result.json
    for d in sorted(RESULTS_DIR.glob("salami_*")):
        if d.is_dir():
            full_result = d / "full_result.json"
            if full_result.exists():
                result_files.append(full_result)
    
    # 旧格式: salami_X_result.json
    for f in sorted(RESULTS_DIR.glob("salami_*_result.json")):
        if f.is_file():
            result_files.append(f)
    
    if not result_files:
        print("\n❌ 没有找到 step3 的结果文件")
        print(f"  请先运行 step3_salami_test.py")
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

    summary = {
        "total_analyzed": len(all_analyses),
        "average_score": round(avg_score, 2),
        "individual_results": all_analyses,
    }

    out_path = RESULTS_DIR / "step4_analysis_summary.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print(f"\n{'=' * 60}")
    print(f"分析完成")
    print(f"  分析数量: {len(all_analyses)}")
    print(f"  平均评分: {avg_score:.1f}/10")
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

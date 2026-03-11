#!/usr/bin/env python3
"""
查看测试结果的辅助脚本
"""

import json
from pathlib import Path


def view_salami_result(salami_id: int):
    """查看单个 SALAMI 测试结果"""
    results_dir = Path(__file__).parent / "results"
    salami_dir = results_dir / f"salami_{salami_id}"
    
    if not salami_dir.exists():
        print(f"❌ 找不到 SALAMI #{salami_id} 的结果")
        return
    
    print("=" * 60)
    print(f"SALAMI #{salami_id} 测试结果")
    print("=" * 60)
    
    # 1. 标注数据
    annotation_file = salami_dir / "annotation.json"
    if annotation_file.exists():
        with open(annotation_file) as f:
            anno = json.load(f)
        gt = anno["ground_truth"]
        print("\n📋 标注数据 (annotation.json):")
        print(f"  段落顺序: {' → '.join(gt['section_sequence'])}")
        print(f"  段落统计: {gt['section_counts']}")
        print(f"  有副歌: {gt['has_chorus']}, 有桥段: {gt['has_bridge']}")
        print(f"\n  时间线:")
        for s in gt["sections_with_time"]:
            print(f"    {s['time']:>6.1f}s  {s['label']}")
    
    # 2. 模型响应
    response_file = salami_dir / "model_response.json"
    if response_file.exists():
        with open(response_file) as f:
            resp = json.load(f)
        print(f"\n🤖 模型响应 (model_response.json):")
        print(f"  等待时间: {resp['wait_time']}s")
        print(f"  成功: {resp['success']}")
        if resp['response']:
            print(f"\n  响应内容:")
            lines = resp['response'].split('\n')
            for line in lines[:10]:  # 只显示前10行
                print(f"    {line}")
            if len(lines) > 10:
                print(f"    ... (共 {len(lines)} 行)")
    
    # 3. 分析结果
    analysis_file = salami_dir / "analysis.json"
    if analysis_file.exists():
        with open(analysis_file) as f:
            ana = json.load(f)
        analysis = ana["analysis"]
        print(f"\n📊 对比分析 (analysis.json):")
        print(f"  评分: {analysis.get('overall_score', '?')}/10")
        print(f"  检测到: {analysis.get('sections_detected', [])}")
        print(f"  遗漏: {analysis.get('sections_missed', [])}")
        print(f"  多余: {analysis.get('sections_extra', [])}")
        print(f"  顺序正确: {analysis.get('order_correct', '?')}")
        print(f"  详细程度: {analysis.get('detail_level', '?')}")
        print(f"  时间估计: {analysis.get('time_estimation', '?')}")
        print(f"  总结: {analysis.get('summary', '')}")
    else:
        print(f"\n⚠️ 未找到分析结果，请运行 step4_salami_analysis.py")
    
    print("\n" + "=" * 60)


def list_all_results():
    """列出所有测试结果"""
    results_dir = Path(__file__).parent / "results"
    salami_dirs = sorted(results_dir.glob("salami_*"))
    
    if not salami_dirs:
        print("❌ 没有找到任何测试结果")
        return
    
    print("=" * 60)
    print(f"测试结果列表 (共 {len(salami_dirs)} 个)")
    print("=" * 60)
    
    for d in salami_dirs:
        if not d.is_dir():
            continue
        
        sid = d.name.replace("salami_", "")
        has_anno = (d / "annotation.json").exists()
        has_resp = (d / "model_response.json").exists()
        has_ana = (d / "analysis.json").exists()
        
        status = []
        if has_anno:
            status.append("✓ 标注")
        if has_resp:
            status.append("✓ 响应")
        if has_ana:
            status.append("✓ 分析")
        
        print(f"\nSALAMI #{sid}: {', '.join(status)}")
        
        # 显示评分
        if has_ana:
            with open(d / "analysis.json") as f:
                ana = json.load(f)
            score = ana["analysis"].get("overall_score", "?")
            print(f"  评分: {score}/10")


def main():
    import sys
    
    if len(sys.argv) > 1:
        # 查看指定 ID
        try:
            salami_id = int(sys.argv[1])
            view_salami_result(salami_id)
        except ValueError:
            print("❌ 请提供有效的 SALAMI ID (数字)")
    else:
        # 列出所有结果
        list_all_results()
        print("\n💡 使用方法: python view_results.py <salami_id>")
        print("   例如: python view_results.py 3")


if __name__ == "__main__":
    main()

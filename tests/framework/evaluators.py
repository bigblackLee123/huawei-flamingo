#!/usr/bin/env python3
"""
评估器 - 对比模型响应和 ground truth
支持不同的评估方法：基于规则、基于 LLM、人工评估
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import os
import json
import httpx
import asyncio
from pathlib import Path
from dotenv import load_dotenv


class Evaluator(ABC):
    """评估器基类"""
    
    @abstractmethod
    async def evaluate(
        self,
        model_response: str,
        ground_truth: Dict[str, Any],
        prompt: str,
        dataset: str
    ) -> Dict[str, Any]:
        """
        评估模型响应
        
        Returns:
            评估结果字典，包含指标和分析
        """
        pass


class MinimaxEvaluator(Evaluator):
    """使用 MiniMax API 进行评估"""
    
    def __init__(self):
        load_dotenv()
        self.api_key = os.getenv("MINIMAX_API_KEY", "")
        self.api_url = "https://api.minimax.chat/v1/text/chatcompletion_v2"
    
    async def evaluate(
        self,
        model_response: str,
        ground_truth: Dict[str, Any],
        prompt: str,
        dataset: str
    ) -> Dict[str, Any]:
        """使用 MiniMax 评估"""
        if not self.api_key:
            return {"error": "MINIMAX_API_KEY not configured"}
        
        # 根据数据集类型选择评估 prompt
        if dataset == "salami":
            eval_prompt = self._build_salami_eval_prompt(model_response, ground_truth)
        elif dataset == "ballroom":
            eval_prompt = self._build_ballroom_eval_prompt(model_response, ground_truth)
        elif dataset == "gtzan":
            eval_prompt = self._build_gtzan_eval_prompt(model_response, ground_truth)
        else:
            eval_prompt = self._build_generic_eval_prompt(model_response, ground_truth)
        
        # 调用 API
        result = await self._call_minimax(eval_prompt)
        return result or {"error": "API call failed"}
    
    def _build_salami_eval_prompt(self, response: str, gt: Dict[str, Any]) -> str:
        """构建 SALAMI 评估 prompt"""
        seq = " → ".join(gt["section_sequence"])
        counts = gt["section_counts"]
        timed = "\n".join(
            f"  {s['time']:>6.1f}s  {s['label']}" 
            for s in gt["sections_with_time"]
        )
        
        return f"""你是音乐信息检索（MIR）评估专家。对比人工标注和模型预测的音乐结构。

## 人工标注（Ground Truth）
段落顺序: {seq}
段落统计: {json.dumps(counts, ensure_ascii=False)}

带时间戳:
{timed}

## 模型预测
{response}

## 输出 JSON（不要其他内容）：
{{
  "sections_detected": ["模型提到的段落类型"],
  "sections_missed": ["标注中有但模型未提到的"],
  "sections_extra": ["模型提到但标注中没有的"],
  "order_correct": true/false,
  "time_comparisons": [
    {{"section": "段落名", "ground_truth_time": 时间, "predicted_time": 时间或null, "difference": 差值或null}}
  ],
  "avg_time_error": 平均时间误差(秒)或null,
  "time_estimation_quality": "accurate(<5s)/approximate(5-15s)/poor(>15s)/none",
  "detail_level": "high/medium/low",
  "overall_score": 0-10,
  "summary": "一句话总结"
}}"""
    
    def _build_ballroom_eval_prompt(self, response: str, gt: Dict[str, Any]) -> str:
        """构建 Ballroom 评估 prompt"""
        return f"""你是音乐信息检索（MIR）评估专家。对比人工标注和模型预测的 BPM 和拍号。

## 人工标注（Ground Truth）
- BPM: {gt['bpm']}
- 拍号: {gt['time_signature']} ({gt['beats_per_bar']} 拍)
- 总拍数: {gt['total_beats']}
- 时长: {gt['duration']:.1f}s

## 模型预测
{response}

## 输出 JSON（不要其他内容）：
{{
  "predicted_bpm": 模型预测的BPM或null,
  "predicted_time_signature": "拍号"或null,
  "bpm_error": BPM误差或null,
  "bpm_error_percent": 误差百分比或null,
  "bpm_accuracy": "accurate(<5)/close(5-10)/poor(>10)/none",
  "time_signature_correct": true/false/null,
  "rhythm_description": "节奏描述"或null,
  "overall_score": 0-10,
  "summary": "一句话总结"
}}

注意：BPM 误差 ±5 以内算 accurate，±10 以内算 close"""
    
    def _build_gtzan_eval_prompt(self, response: str, gt: Dict[str, Any]) -> str:
        """构建 GTZAN 评估 prompt"""
        return f"""你是音乐信息检索（MIR）评估专家。判断流派分类是否正确。

## 正确流派（Ground Truth）
{gt['genre']}

## 模型预测
{response}

## 输出 JSON（不要其他内容）：
{{
  "predicted_genre": "模型预测的流派"或null,
  "correct": true/false,
  "confidence": "high/medium/low/unknown",
  "reasoning_quality": "good/fair/poor/none",
  "overall_score": 0-10,
  "summary": "一句话总结"
}}"""
    
    def _build_generic_eval_prompt(self, response: str, gt: Dict[str, Any]) -> str:
        """通用评估 prompt"""
        return f"""评估模型响应的质量。

## Ground Truth
{json.dumps(gt, ensure_ascii=False, indent=2)}

## 模型响应
{response}

## 输出 JSON：
{{
  "overall_score": 0-10,
  "summary": "评估总结"
}}"""
    
    async def _call_minimax(self, prompt: str) -> Optional[Dict[str, Any]]:
        """调用 MiniMax API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        
        payload = {
            "model": "MiniMax-Text-01",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.1,
            "max_tokens": 1024,
        }
        
        try:
            async with httpx.AsyncClient(timeout=60) as client:
                resp = await client.post(self.api_url, headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
            
            text = data["choices"][0]["message"]["content"].strip()
            
            # 去掉 markdown 代码块
            if text.startswith("```"):
                text = text.split("\n", 1)[1]
                text = text.rsplit("```", 1)[0]
            
            return json.loads(text.strip())
        except Exception as e:
            print(f"  ⚠️ MiniMax API 调用失败: {e}")
            return None


class RuleBasedEvaluator(Evaluator):
    """基于规则的评估器（用于简单任务如流派分类）"""
    
    async def evaluate(
        self,
        model_response: str,
        ground_truth: Dict[str, Any],
        prompt: str,
        dataset: str
    ) -> Dict[str, Any]:
        """基于规则评估"""
        if dataset == "gtzan":
            return self._evaluate_genre(model_response, ground_truth)
        elif dataset == "ballroom":
            return self._evaluate_bpm(model_response, ground_truth)
        else:
            return {"error": "Rule-based evaluation not supported for this dataset"}
    
    def _evaluate_genre(self, response: str, gt: Dict[str, Any]) -> Dict[str, Any]:
        """评估流派分类"""
        response_lower = response.lower()
        true_genre = gt["genre"].lower()
        
        # 简单的字符串匹配
        correct = true_genre in response_lower
        
        # 提取预测的流派（简单实现）
        genres = ["blues", "classical", "country", "disco", "hiphop", 
                 "jazz", "metal", "pop", "reggae", "rock"]
        predicted = None
        for g in genres:
            if g in response_lower:
                predicted = g
                break
        
        return {
            "predicted_genre": predicted,
            "correct": correct,
            "overall_score": 10 if correct else 0,
            "summary": f"预测 {predicted}，正确答案 {true_genre}"
        }
    
    def _evaluate_bpm(self, response: str, gt: Dict[str, Any]) -> Dict[str, Any]:
        """评估 BPM（简单提取数字）"""
        import re
        
        # 提取数字
        numbers = re.findall(r'\b\d+\b', response)
        if not numbers:
            return {
                "predicted_bpm": None,
                "bpm_error": None,
                "overall_score": 0,
                "summary": "未找到 BPM 数值"
            }
        
        # 假设第一个数字是 BPM
        predicted_bpm = int(numbers[0])
        true_bpm = gt["bpm"]
        error = abs(predicted_bpm - true_bpm)
        
        # 评分
        if error < 5:
            score = 10
            accuracy = "accurate"
        elif error < 10:
            score = 7
            accuracy = "close"
        else:
            score = max(0, 10 - error // 5)
            accuracy = "poor"
        
        return {
            "predicted_bpm": predicted_bpm,
            "bpm_error": error,
            "bpm_accuracy": accuracy,
            "overall_score": score,
            "summary": f"预测 {predicted_bpm} BPM，误差 {error}"
        }


class ManualEvaluator(Evaluator):
    """人工评估（仅保存结果，不自动评分）"""
    
    async def evaluate(
        self,
        model_response: str,
        ground_truth: Dict[str, Any],
        prompt: str,
        dataset: str
    ) -> Dict[str, Any]:
        """不进行自动评估，返回空结果"""
        return {
            "evaluation_method": "manual",
            "summary": "需要人工评估"
        }


# 注册评估器
EVALUATORS = {
    "minimax": MinimaxEvaluator,
    "rule_based": RuleBasedEvaluator,
    "manual": ManualEvaluator,
}


def get_evaluator(evaluator_name: str) -> Evaluator:
    """获取评估器"""
    if evaluator_name not in EVALUATORS:
        raise ValueError(f"未知评估器: {evaluator_name}，支持: {list(EVALUATORS.keys())}")
    return EVALUATORS[evaluator_name]()

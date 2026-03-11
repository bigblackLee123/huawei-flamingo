#!/usr/bin/env python3
"""
Music Flamingo 自动化测试脚本
自动上传音频到 musicflamingo.org，获取流派识别结果，并计算准确率
"""

import os
import json
import time
from pathlib import Path
from typing import Dict, List, Tuple
import pandas as pd
from tqdm import tqdm


class MusicFlamingoTester:
    """Music Flamingo 模型测试器"""
    
    def __init__(self, dataset_path: str, output_dir: str = "results"):
        self.dataset_path = dataset_path
        self.output_dir = output_dir
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # GTZAN 流派列表
        self.genres = [
            'blues', 'classical', 'country', 'disco', 'hiphop',
            'jazz', 'metal', 'pop', 'reggae', 'rock'
        ]
        
    def load_dataset(self) -> List[Dict]:
        """加载 GTZAN 数据集"""
        from datasets import load_from_disk
        
        print("正在加载 GTZAN 数据集...")
        dataset = load_from_disk(self.dataset_path)
        
        # 提取音频文件路径和标签
        samples = []
        dataset_no_audio = dataset['train'].with_format('python', columns=['file', 'genre'])
        genre_feature = dataset['train'].features['genre']
        
        for idx, item in enumerate(dataset_no_audio):
            genre_id = item['genre']
            genre_name = genre_feature.names[genre_id]
            samples.append({
                'id': idx,
                'file': item['file'],
                'true_genre': genre_name
            })
        
        print(f"✓ 加载了 {len(samples)} 个样本")
        return samples
    
    def test_with_browser(self, audio_file: str, prompt: str) -> str:
        """
        使用浏览器自动化上传音频并获取结果
        这里需要实现浏览器自动化逻辑
        """
        # TODO: 实现 Playwright/Selenium 自动化
        # 1. 打开 https://musicflamingo.org/
        # 2. 上传音频文件
        # 3. 输入 prompt
        # 4. 等待结果
        # 5. 提取流派识别结果
        
        raise NotImplementedError("浏览器自动化待实现")
    
    def test_with_api(self, audio_file: str, prompt: str) -> str:
        """
        使用 API 方式测试（如果 Music Flamingo 提供 API）
        或者使用 MiniMax API 作为替代
        """
        # TODO: 实现 API 调用
        raise NotImplementedError("API 调用待实现")
    
    def parse_genre_from_response(self, response: str) -> str:
        """
        从模型响应中提取流派
        """
        response_lower = response.lower()
        
        # 查找流派关键词
        for genre in self.genres:
            if genre in response_lower:
                return genre
        
        return "unknown"
    
    def run_evaluation(self, max_samples: int = None, method: str = "browser"):
        """
        运行完整评估
        
        Args:
            max_samples: 最大测试样本数（None 表示全部）
            method: 测试方法 ("browser" 或 "api")
        """
        samples = self.load_dataset()
        
        if max_samples:
            samples = samples[:max_samples]
        
        print(f"\n开始评估 {len(samples)} 个样本...")
        print("=" * 60)
        
        results = []
        correct = 0
        
        prompt_template = "Please identify the music genre of this audio. Choose from: blues, classical, country, disco, hiphop, jazz, metal, pop, reggae, rock."
        
        for sample in tqdm(samples, desc="测试进度"):
            try:
                # 根据方法选择测试方式
                if method == "browser":
                    response = self.test_with_browser(sample['file'], prompt_template)
                else:
                    response = self.test_with_api(sample['file'], prompt_template)
                
                predicted_genre = self.parse_genre_from_response(response)
                is_correct = predicted_genre == sample['true_genre']
                
                if is_correct:
                    correct += 1
                
                results.append({
                    'id': sample['id'],
                    'file': sample['file'],
                    'true_genre': sample['true_genre'],
                    'predicted_genre': predicted_genre,
                    'correct': is_correct,
                    'response': response
                })
                
                # 避免请求过快
                time.sleep(2)
                
            except Exception as e:
                print(f"\n错误处理样本 {sample['id']}: {e}")
                results.append({
                    'id': sample['id'],
                    'file': sample['file'],
                    'true_genre': sample['true_genre'],
                    'predicted_genre': 'error',
                    'correct': False,
                    'response': str(e)
                })
        
        # 计算准确率
        accuracy = correct / len(results) if results else 0
        
        # 保存结果
        self.save_results(results, accuracy)
        
        # 打印总结
        self.print_summary(results, accuracy)
    
    def save_results(self, results: List[Dict], accuracy: float):
        """保存结果到文件"""
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        
        # 保存详细结果（JSON）
        json_path = os.path.join(self.output_dir, f"results_{timestamp}.json")
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump({
                'accuracy': accuracy,
                'total_samples': len(results),
                'correct_predictions': sum(1 for r in results if r['correct']),
                'results': results
            }, f, indent=2, ensure_ascii=False)
        
        print(f"\n✓ 详细结果已保存到: {json_path}")
        
        # 保存 CSV 格式
        csv_path = os.path.join(self.output_dir, f"results_{timestamp}.csv")
        df = pd.DataFrame(results)
        df.to_csv(csv_path, index=False)
        print(f"✓ CSV 结果已保存到: {csv_path}")
    
    def print_summary(self, results: List[Dict], accuracy: float):
        """打印评估总结"""
        print("\n" + "=" * 60)
        print("评估总结")
        print("=" * 60)
        print(f"总样本数: {len(results)}")
        print(f"正确预测: {sum(1 for r in results if r['correct'])}")
        print(f"准确率: {accuracy * 100:.2f}%")
        
        # 按流派统计
        print("\n各流派准确率:")
        print("-" * 40)
        
        genre_stats = {}
        for result in results:
            genre = result['true_genre']
            if genre not in genre_stats:
                genre_stats[genre] = {'total': 0, 'correct': 0}
            genre_stats[genre]['total'] += 1
            if result['correct']:
                genre_stats[genre]['correct'] += 1
        
        for genre in sorted(genre_stats.keys()):
            stats = genre_stats[genre]
            acc = stats['correct'] / stats['total'] * 100 if stats['total'] > 0 else 0
            print(f"  {genre:12s}: {acc:5.1f}% ({stats['correct']}/{stats['total']})")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Music Flamingo 自动化测试')
    parser.add_argument('--dataset', type=str, default='datasets/gtzan',
                        help='GTZAN 数据集路径')
    parser.add_argument('--output', type=str, default='results',
                        help='结果输出目录')
    parser.add_argument('--max-samples', type=int, default=None,
                        help='最大测试样本数（默认全部）')
    parser.add_argument('--method', type=str, choices=['browser', 'api'],
                        default='browser', help='测试方法')
    
    args = parser.parse_args()
    
    tester = MusicFlamingoTester(args.dataset, args.output)
    tester.run_evaluation(max_samples=args.max_samples, method=args.method)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
测试配置 - 定义测试任务的配置结构
支持 YAML/JSON 格式的配置文件
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from pathlib import Path
import yaml
import json


@dataclass
class TestConfig:
    """测试配置"""
    
    # 基本信息
    name: str
    description: str
    dataset: str  # salami, ballroom, gtzan
    
    # Prompt 配置
    prompt_template: str  # 模板名称
    prompt_variables: Dict[str, Any] = field(default_factory=dict)  # 模板变量
    custom_prompt: Optional[str] = None  # 自定义 prompt（覆盖模板）
    
    # 测试范围
    max_samples: Optional[int] = None  # 最多测试多少个样本
    sample_ids: Optional[List[Any]] = None  # 指定样本 ID
    sample_filter: Optional[Dict[str, Any]] = None  # 过滤条件
    
    # 评估配置
    evaluator: str = "minimax"  # minimax, rule_based, manual
    evaluation_prompt_template: Optional[str] = None  # 评估用的 prompt 模板
    metrics: List[str] = field(default_factory=list)  # 要计算的指标
    
    # 输出配置
    output_dir: str = "results"
    save_screenshots: bool = True
    save_audio: bool = False
    
    # 浏览器配置
    headless: bool = False
    wait_timeout: int = 180
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "name": self.name,
            "description": self.description,
            "dataset": self.dataset,
            "prompt_template": self.prompt_template,
            "prompt_variables": self.prompt_variables,
            "custom_prompt": self.custom_prompt,
            "max_samples": self.max_samples,
            "sample_ids": self.sample_ids,
            "sample_filter": self.sample_filter,
            "evaluator": self.evaluator,
            "evaluation_prompt_template": self.evaluation_prompt_template,
            "metrics": self.metrics,
            "output_dir": self.output_dir,
            "save_screenshots": self.save_screenshots,
            "save_audio": self.save_audio,
            "headless": self.headless,
            "wait_timeout": self.wait_timeout,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TestConfig":
        """从字典创建"""
        return cls(**data)
    
    @classmethod
    def from_yaml(cls, path: Path) -> "TestConfig":
        """从 YAML 文件加载"""
        with open(path) as f:
            data = yaml.safe_load(f)
        return cls.from_dict(data)
    
    @classmethod
    def from_json(cls, path: Path) -> "TestConfig":
        """从 JSON 文件加载"""
        with open(path) as f:
            data = json.load(f)
        return cls.from_dict(data)
    
    def save_yaml(self, path: Path):
        """保存为 YAML"""
        with open(path, 'w') as f:
            yaml.dump(self.to_dict(), f, default_flow_style=False, allow_unicode=True)
    
    def save_json(self, path: Path):
        """保存为 JSON"""
        with open(path, 'w') as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)


def create_example_configs(output_dir: Path):
    """创建示例配置文件"""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # SALAMI 基础结构分析
    salami_basic = TestConfig(
        name="salami_structure_basic",
        description="SALAMI 数据集基础结构分析测试",
        dataset="salami",
        prompt_template="salami_structure_basic",
        max_samples=10,
        evaluator="minimax",
        metrics=["section_detection", "section_order", "time_accuracy"],
    )
    salami_basic.save_yaml(output_dir / "salami_basic.yaml")
    
    # SALAMI 详细结构分析
    salami_detailed = TestConfig(
        name="salami_structure_detailed",
        description="SALAMI 数据集详细结构分析测试",
        dataset="salami",
        prompt_template="salami_structure_detailed",
        max_samples=5,
        evaluator="minimax",
        metrics=["section_detection", "section_order", "time_accuracy", "description_quality"],
    )
    salami_detailed.save_yaml(output_dir / "salami_detailed.yaml")
    
    # Ballroom BPM 基础测试
    ballroom_basic = TestConfig(
        name="ballroom_bpm_basic",
        description="Ballroom 数据集 BPM 和拍号测试",
        dataset="ballroom",
        prompt_template="ballroom_bpm_basic",
        max_samples=20,
        evaluator="minimax",
        metrics=["bpm_accuracy", "time_signature_accuracy"],
    )
    ballroom_basic.save_yaml(output_dir / "ballroom_basic.yaml")
    
    # Ballroom 详细测试（按风格）
    ballroom_waltz = TestConfig(
        name="ballroom_waltz",
        description="Ballroom 华尔兹专项测试",
        dataset="ballroom",
        prompt_template="ballroom_bpm_detailed",
        prompt_variables={"style": "Waltz", "expected_bpm": "80-90"},
        sample_filter={"style": "Waltz"},
        max_samples=10,
        evaluator="minimax",
        metrics=["bpm_accuracy", "time_signature_accuracy", "style_recognition"],
    )
    ballroom_waltz.save_yaml(output_dir / "ballroom_waltz.yaml")
    
    # GTZAN 流派分类
    gtzan_basic = TestConfig(
        name="gtzan_genre_basic",
        description="GTZAN 流派分类基础测试",
        dataset="gtzan",
        prompt_template="gtzan_genre_basic",
        max_samples=100,
        evaluator="rule_based",
        metrics=["accuracy", "precision", "recall", "f1"],
    )
    gtzan_basic.save_yaml(output_dir / "gtzan_basic.yaml")
    
    # 自定义 prompt 示例
    custom_test = TestConfig(
        name="custom_test",
        description="自定义 prompt 测试示例",
        dataset="salami",
        prompt_template="custom",
        custom_prompt="Tell me about the musical structure of this piece, focusing on repetition patterns.",
        max_samples=5,
        evaluator="manual",
        metrics=[],
    )
    custom_test.save_yaml(output_dir / "custom_example.yaml")
    
    print(f"✓ 已创建 {len(list(output_dir.glob('*.yaml')))} 个示例配置文件到: {output_dir}")


if __name__ == "__main__":
    # 创建示例配置
    config_dir = Path(__file__).parent.parent / "configs"
    create_example_configs(config_dir)
    
    # 测试加载
    print("\n测试加载配置:")
    for config_file in sorted(config_dir.glob("*.yaml")):
        config = TestConfig.from_yaml(config_file)
        print(f"  - {config.name}: {config.description}")

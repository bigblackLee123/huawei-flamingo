#!/usr/bin/env python3
"""
数据集适配器 - 为不同数据集提供统一接口
每个适配器负责：
1. 加载标注数据
2. 提取 ground truth
3. 返回标准化的数据结构
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, List, Any, Optional
import json


class DatasetAdapter(ABC):
    """数据集适配器基类"""
    
    def __init__(self, dataset_root: Path):
        self.dataset_root = Path(dataset_root)
    
    @abstractmethod
    def get_available_samples(self) -> List[Dict[str, Any]]:
        """获取所有可用样本的列表"""
        pass
    
    @abstractmethod
    def load_annotation(self, sample_id: Any) -> Optional[Dict[str, Any]]:
        """加载单个样本的标注数据"""
        pass
    
    @abstractmethod
    def get_audio_path(self, sample_id: Any) -> Optional[Path]:
        """获取音频文件路径"""
        pass
    
    @abstractmethod
    def extract_ground_truth(self, annotation: Dict[str, Any]) -> Dict[str, Any]:
        """从标注中提取 ground truth 信息"""
        pass


class SalamiAdapter(DatasetAdapter):
    """SALAMI 数据集适配器 - 音乐结构分析"""
    
    def __init__(self, dataset_root: Path):
        super().__init__(dataset_root)
        self.audio_dir = self.dataset_root / "salami_audio"
        self.anno_dir = self.dataset_root / "salami" / "annotations"
    
    def get_available_samples(self) -> List[Dict[str, Any]]:
        """获取有音频和标注的样本"""
        if not self.audio_dir.exists():
            return []
        
        samples = []
        for audio_file in self.audio_dir.glob("*.mp3"):
            salami_id = int(audio_file.stem)
            if self._has_annotation(salami_id):
                samples.append({
                    "id": salami_id,
                    "audio_path": audio_file,
                    "dataset": "salami"
                })
        return sorted(samples, key=lambda x: x["id"])
    
    def _has_annotation(self, salami_id: int) -> bool:
        """检查是否有标注"""
        anno_dir = self.anno_dir / str(salami_id) / "parsed"
        if not anno_dir.exists():
            return False
        return (anno_dir / "textfile1_functions.txt").exists() or \
               (anno_dir / "textfile2_functions.txt").exists()
    
    def load_annotation(self, sample_id: int) -> Optional[Dict[str, Any]]:
        """加载 SALAMI 标注"""
        anno_dir = self.anno_dir / str(sample_id) / "parsed"
        if not anno_dir.exists():
            return None
        
        # 优先 textfile1，否则 textfile2
        for i in [1, 2]:
            fpath = anno_dir / f"textfile{i}_functions.txt"
            if fpath.exists():
                sections = []
                with open(fpath) as f:
                    for line in f:
                        parts = line.strip().split('\t')
                        if len(parts) == 2:
                            t, label = float(parts[0]), parts[1]
                            if label not in ("Silence", "End"):
                                sections.append({"time": round(t, 1), "label": label})
                if sections:
                    return {"sections": sections, "source_file": str(fpath)}
        return None
    
    def get_audio_path(self, sample_id: int) -> Optional[Path]:
        """获取音频路径"""
        audio_path = self.audio_dir / f"{sample_id}.mp3"
        return audio_path if audio_path.exists() else None
    
    def extract_ground_truth(self, annotation: Dict[str, Any]) -> Dict[str, Any]:
        """提取结构化的 ground truth"""
        sections = annotation["sections"]
        all_labels = [s["label"] for s in sections]
        
        # 过滤 no_function
        named = [s for s in sections if s["label"] != "no_function"]
        named_labels = [s["label"] for s in named]
        
        counts = {}
        for l in named_labels:
            counts[l] = counts.get(l, 0) + 1
        
        return {
            "section_sequence": named_labels,
            "section_sequence_full": all_labels,
            "section_counts": counts,
            "has_chorus": "Chorus" in named_labels,
            "has_bridge": "Bridge" in named_labels,
            "has_solo": "Solo" in named_labels,
            "has_intro": "Intro" in named_labels,
            "has_outro": any(l in ("Outro", "Fade-out") for l in named_labels),
            "num_unique_sections": len(set(named_labels)),
            "total_named_segments": len(named_labels),
            "first_section": named_labels[0] if named_labels else None,
            "sections_with_time": named,
            "all_sections_with_time": sections,
        }


class BallroomAdapter(DatasetAdapter):
    """Ballroom 数据集适配器 - BPM 和拍号"""
    
    def __init__(self, dataset_root: Path):
        super().__init__(dataset_root)
        self.audio_dir = self.dataset_root / "ballroom" / "BallroomData"
        self.anno_dir = self.dataset_root / "ballroom" / "BallroomAnnotations"
    
    def get_available_samples(self) -> List[Dict[str, Any]]:
        """获取有音频和标注的样本"""
        if not self.audio_dir.exists():
            return []
        
        samples = []
        for style_dir in self.audio_dir.iterdir():
            if not style_dir.is_dir():
                continue
            
            for audio_file in style_dir.glob("*.wav"):
                basename = audio_file.stem
                beats_file = self.anno_dir / f"{basename}.beats"
                if beats_file.exists():
                    samples.append({
                        "id": basename,
                        "audio_path": audio_file,
                        "style": style_dir.name,
                        "dataset": "ballroom"
                    })
        return samples
    
    def load_annotation(self, sample_id: str) -> Optional[Dict[str, Any]]:
        """加载 .beats 标注文件"""
        beats_file = self.anno_dir / f"{sample_id}.beats"
        if not beats_file.exists():
            return None
        
        times = []
        beat_nums = []
        
        with open(beats_file) as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) >= 2:
                    times.append(float(parts[0]))
                    beat_nums.append(int(parts[1]))
        
        if len(times) < 2:
            return None
        
        return {
            "times": times,
            "beat_nums": beat_nums,
            "source_file": str(beats_file)
        }
    
    def get_audio_path(self, sample_id: str) -> Optional[Path]:
        """获取音频路径（需要遍历风格目录）"""
        for style_dir in self.audio_dir.iterdir():
            if style_dir.is_dir():
                audio_path = style_dir / f"{sample_id}.wav"
                if audio_path.exists():
                    return audio_path
        return None
    
    def extract_ground_truth(self, annotation: Dict[str, Any]) -> Dict[str, Any]:
        """计算 BPM 和拍号"""
        times = annotation["times"]
        beat_nums = annotation["beat_nums"]
        
        # 计算 BPM
        intervals = [times[i+1] - times[i] for i in range(len(times)-1)]
        avg_interval = sum(intervals) / len(intervals)
        bpm = 60.0 / avg_interval
        
        # 判断拍号
        max_beat = max(beat_nums)
        time_signature = f"{max_beat}/4"
        
        # 统计下拍间隔
        downbeat_times = [times[i] for i, b in enumerate(beat_nums) if b == 1]
        if len(downbeat_times) >= 2:
            bar_intervals = [downbeat_times[i+1] - downbeat_times[i] 
                           for i in range(len(downbeat_times)-1)]
            avg_bar_duration = sum(bar_intervals) / len(bar_intervals)
        else:
            avg_bar_duration = None
        
        return {
            "bpm": round(bpm, 1),
            "time_signature": time_signature,
            "beats_per_bar": max_beat,
            "total_beats": len(times),
            "duration": times[-1] if times else 0,
            "avg_bar_duration": round(avg_bar_duration, 2) if avg_bar_duration else None,
        }


class GTZANAdapter(DatasetAdapter):
    """GTZAN 数据集适配器 - 流派分类"""
    
    def __init__(self, dataset_root: Path):
        super().__init__(dataset_root)
        self.dataset_dir = self.dataset_root / "gtzan"
    
    def get_available_samples(self) -> List[Dict[str, Any]]:
        """获取所有样本（从 Hugging Face datasets 加载）"""
        try:
            from datasets import load_from_disk
            dataset = load_from_disk(str(self.dataset_dir))
            
            samples = []
            for idx, item in enumerate(dataset["train"]):
                samples.append({
                    "id": idx,
                    "genre": item["genre"],
                    "dataset": "gtzan",
                    "audio_data": item["audio"]  # 包含采样率和数组
                })
            return samples
        except Exception as e:
            print(f"加载 GTZAN 失败: {e}")
            return []
    
    def load_annotation(self, sample_id: int) -> Optional[Dict[str, Any]]:
        """GTZAN 的标注就是流派标签"""
        try:
            from datasets import load_from_disk
            dataset = load_from_disk(str(self.dataset_dir))
            item = dataset["train"][sample_id]
            return {
                "genre": item["genre"],
                "audio": item["audio"]
            }
        except Exception:
            return None
    
    def get_audio_path(self, sample_id: int) -> Optional[Path]:
        """GTZAN 音频在内存中，需要临时保存"""
        # 返回 None，由测试引擎处理内存音频
        return None
    
    def extract_ground_truth(self, annotation: Dict[str, Any]) -> Dict[str, Any]:
        """提取流派标签"""
        return {
            "genre": annotation["genre"],
            "task": "genre_classification"
        }


# 注册所有适配器
ADAPTERS = {
    "salami": SalamiAdapter,
    "ballroom": BallroomAdapter,
    "gtzan": GTZANAdapter,
}


def get_adapter(dataset_name: str, dataset_root: Path) -> DatasetAdapter:
    """获取数据集适配器"""
    if dataset_name not in ADAPTERS:
        raise ValueError(f"未知数据集: {dataset_name}，支持: {list(ADAPTERS.keys())}")
    return ADAPTERS[dataset_name](dataset_root)

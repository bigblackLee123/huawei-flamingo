# Ballroom 数据集

## 数据集概述

Ballroom 是一个专门用于节奏和节拍分析的音乐数据集。

### 包含内容

- **音频文件**: 698 首，约 1.5 GB
- **节拍标注**: 每首歌的 beat 和 bar（小节）标注
- **舞蹈风格**: 8 种
  - ChaChaCha
  - Jive
  - Quickstep
  - Rumba
  - Samba
  - Tango
  - VienneseWaltz
  - Waltz

### 标注格式

每个 `.beats` 文件包含：
```
<时间(秒)> <节拍ID>
```

示例：
```
9.430022675  3
```
表示第 3 拍位于 9.43 秒

- **节拍ID = 1**: 下拍（downbeat，小节的第一拍）
- **节拍ID = 2,3,4...**: 小节内的其他拍

## 下载方法

### 下载 50 首（默认）
```bash
cd data_collect
python download_ballroom.py
```

### 下载指定数量
```bash
# 下载 100 首
python download_ballroom.py -n 100

# 下载 30 首
python download_ballroom.py -n 30
```

### 只下载标注（轻量级，适合快速测试）
```bash
python download_ballroom.py --annotations-only
```

### 只下载音频
```bash
python download_ballroom.py --audio-only
```

### 查看数据集信息
```bash
python download_ballroom.py --info
```

## 数据集特点

✓ 包含精确的节拍点标注  
✓ 包含下拍（downbeat）标注  
✓ 适合节奏分析和节拍跟踪研究  
✓ 每种舞蹈风格有固定的 BPM 范围  
✓ 音频质量好，适合算法测试

## 使用场景

- 节拍检测（Beat Tracking）
- 下拍检测（Downbeat Detection）
- 节奏分析（Tempo Estimation）
- 舞蹈风格分类
- 音乐信息检索研究

## 引用

如果使用该数据集，请引用：

```
F. Krebs, S. Böck, and G. Widmer. 
Rhythmic Pattern Modeling for Beat and Downbeat Tracking in Musical Audio. 
Proceedings of ISMIR, 2013.
```

## 数据来源

- 音频: http://mtg.upf.edu/ismir2004/contest/tempoContest/
- 标注: https://github.com/CPJKU/BallroomAnnotations

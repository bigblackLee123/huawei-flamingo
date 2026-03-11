#!/usr/bin/env python3
"""
Step 3: Ballroom BPM 和拍号测试
用 Ballroom 音频上传到 Music Flamingo，测试 BPM 估计和拍号识别
"""

import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright


BALLROOM_AUDIO_DIR = Path(__file__).parent.parent.parent / "datasets" / "ballroom" / "BallroomData"
BALLROOM_ANNO_DIR = Path(__file__).parent.parent.parent / "datasets" / "ballroom" / "BallroomAnnotations"


def load_beats_annotation(audio_filename):
    """加载 .beats 标注文件，计算 BPM 和拍号"""
    # 音频文件名格式: ChaChaCha/Albums-Ballroom_Classics4-01.wav
    # 标注文件名格式: Albums-Ballroom_Classics4-01.beats
    
    # 从完整路径提取文件名
    basename = Path(audio_filename).stem  # 去掉 .wav
    beats_file = BALLROOM_ANNO_DIR / f"{basename}.beats"
    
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
    
    # 计算 BPM
    intervals = [times[i+1] - times[i] for i in range(len(times)-1)]
    avg_interval = sum(intervals) / len(intervals)
    bpm = 60.0 / avg_interval
    
    # 判断拍号（3拍还是4拍）
    max_beat = max(beat_nums)
    time_signature = f"{max_beat}/4"
    
    # 统计下拍（beat_num=1）的间隔，算小节长度
    downbeat_times = [times[i] for i, b in enumerate(beat_nums) if b == 1]
    if len(downbeat_times) >= 2:
        bar_intervals = [downbeat_times[i+1] - downbeat_times[i] for i in range(len(downbeat_times)-1)]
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
        "annotation_file": str(beats_file)
    }


def generate_prompt():
    """生成 BPM 和拍号识别的 prompt"""
    prompt = (
        "Analyze the tempo and rhythm of this music. "
        "Please provide:\n"
        "1. The BPM (beats per minute) - give a specific number\n"
        "2. The time signature (e.g., 3/4 for waltz, 4/4 for most other music)\n"
        "3. Whether the rhythm is steady or variable\n\n"
        "Format your answer like:\n"
        "BPM: 120\n"
        "Time signature: 4/4\n"
        "Rhythm: steady"
    )
    return prompt


def get_available_audio():
    """获取有音频和标注的文件列表"""
    if not BALLROOM_AUDIO_DIR.exists():
        return []
    
    available = []
    for style_dir in BALLROOM_AUDIO_DIR.iterdir():
        if not style_dir.is_dir():
            continue
        
        for audio_file in style_dir.glob("*.wav"):
            # 检查是否有对应标注
            basename = audio_file.stem
            beats_file = BALLROOM_ANNO_DIR / f"{basename}.beats"
            if beats_file.exists():
                available.append({
                    "audio_path": str(audio_file),
                    "style": style_dir.name,
                    "basename": basename
                })
    
    return available


async def get_gradio_frame(page):
    """找到 Gradio iframe"""
    iframes = await page.query_selector_all("iframe")
    for el in iframes:
        src = await el.get_attribute("src") or ""
        if "nvidia-music-flamingo" in src:
            return await el.content_frame()
    return None


async def test_one(audio_info, config, browser):
    """测试单个 Ballroom 音频"""
    audio_path = audio_info["audio_path"]
    basename = audio_info["basename"]
    style = audio_info["style"]
    
    # 加载标注
    annotation = load_beats_annotation(audio_path)
    if not annotation:
        print(f"  ❌ 找不到标注: {basename}")
        return None
    
    print(f"\n--- {style} / {basename} ---")
    print(f"  标注 BPM: {annotation['bpm']}")
    print(f"  拍号: {annotation['time_signature']}")
    
    prompt = generate_prompt()
    
    page = await browser.new_page()
    screenshots_dir = Path(__file__).parent / "screenshots"
    screenshots_dir.mkdir(exist_ok=True)
    
    try:
        await page.goto(config["demo_url"], wait_until="domcontentloaded", timeout=60000)
        await asyncio.sleep(15)
        
        frame = await get_gradio_frame(page)
        if not frame:
            print("  ❌ 找不到 Gradio iframe")
            return None
        
        # 上传
        file_input = await frame.query_selector(config["file_input"])
        if not file_input:
            print("  ❌ 找不到文件上传元素")
            return None
        await file_input.set_input_files(audio_path)
        print("  ⏳ 上传中...")
        
        # 等待上传完成
        upload_ok = False
        for _ in range(30):
            await asyncio.sleep(1)
            audio_el = await frame.query_selector("audio")
            if audio_el:
                upload_ok = True
                break
        
        if not upload_ok:
            print("  ⚠️ 未检测到上传完成，等待 10s 后继续")
            await asyncio.sleep(10)
        else:
            print("  ✓ 音频上传完成")
            await asyncio.sleep(2)
        
        # 输入 prompt
        prompt_input = await frame.query_selector(config["prompt_input"])
        if not prompt_input:
            print("  ❌ 找不到 prompt 输入框")
            return None
        await prompt_input.fill(prompt)
        await asyncio.sleep(1)
        
        # 提交
        submit_btn = await frame.query_selector(config["submit_button"])
        if not submit_btn:
            print("  ❌ 找不到提交按钮")
            return None
        await submit_btn.click()
        print("  ✓ 已提交，等待响应...")
        
        # 等待结果
        result_text = None
        max_wait = 180
        waited = 0
        while waited < max_wait:
            await asyncio.sleep(5)
            waited += 5
            try:
                result_el = await frame.query_selector(config["result_textarea"])
                if result_el:
                    text = await result_el.input_value()
                    if text and len(text.strip()) > 5 and "will appear here" not in text.lower():
                        result_text = text.strip()
                        print(f"  ✓ 收到响应 ({waited}s)")
                        break
            except Exception:
                pass
            if waited % 30 == 0:
                print(f"  等待中... {waited}s")
        
        await page.screenshot(path=str(screenshots_dir / f"ballroom_{basename}.png"), full_page=True)
        
        return {
            "basename": basename,
            "style": style,
            "audio_path": audio_path,
            "prompt": prompt,
            "ground_truth": annotation,
            "model_response": result_text,
            "wait_time": waited,
            "success": result_text is not None,
        }
    
    except Exception as e:
        print(f"  ❌ 异常: {e}")
        return None
    finally:
        await page.close()


async def main():
    print("=" * 60)
    print("Step 3: Ballroom BPM 和拍号测试")
    print("=" * 60)
    
    # 加载配置
    config_path = Path(__file__).parent / "element_config.json"
    if not config_path.exists():
        print("❌ 找不到 element_config.json，请先运行 step2")
        return
    with open(config_path) as f:
        config = json.load(f)
    
    # 获取可用音频
    available = get_available_audio()
    print(f"\n可用的 Ballroom 音频+标注: {len(available)} 首")
    
    if not available:
        print("❌ 没有找到音频文件")
        print(f"  请确认音频已下载到: {BALLROOM_AUDIO_DIR}")
        return
    
    # 按风格分组显示
    by_style = {}
    for item in available:
        style = item["style"]
        by_style[style] = by_style.get(style, 0) + 1
    print("\n按风格分布:")
    for style, count in sorted(by_style.items()):
        print(f"  {style}: {count} 首")
    
    # 测试第一首
    test_item = available[0]
    print(f"\n先测试: {test_item['style']} / {test_item['basename']}")
    
    # 显示标注详情
    anno = load_beats_annotation(test_item["audio_path"])
    print(f"\n标注详情:")
    print(f"  BPM: {anno['bpm']}")
    print(f"  拍号: {anno['time_signature']} ({anno['beats_per_bar']} 拍)")
    print(f"  总拍数: {anno['total_beats']}")
    print(f"  时长: {anno['duration']:.1f}s")
    if anno['avg_bar_duration']:
        print(f"  平均小节长度: {anno['avg_bar_duration']}s")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        result = await test_one(test_item, config, browser)
        await browser.close()
    
    if result:
        results_dir = Path(__file__).parent.parent.parent / "results"
        results_dir.mkdir(exist_ok=True)
        
        # 创建 ballroom_X 文件夹
        ballroom_dir = results_dir / f"ballroom_{result['basename']}"
        ballroom_dir.mkdir(exist_ok=True)
        
        # 1. 保存标注数据
        with open(ballroom_dir / "annotation.json", "w", encoding="utf-8") as f:
            json.dump({
                "basename": result["basename"],
                "style": result["style"],
                "ground_truth": result["ground_truth"],
                "source": "Ballroom dataset"
            }, f, indent=2, ensure_ascii=False)
        
        # 2. 保存模型响应
        with open(ballroom_dir / "model_response.json", "w", encoding="utf-8") as f:
            json.dump({
                "basename": result["basename"],
                "prompt": result["prompt"],
                "response": result["model_response"],
                "wait_time": result["wait_time"],
                "success": result["success"]
            }, f, indent=2, ensure_ascii=False)
        
        # 3. 保存完整结果
        with open(ballroom_dir / "full_result.json", "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"\n{'=' * 60}")
        print(f"结果已保存到: {ballroom_dir}/")
        print(f"  - annotation.json (标注数据)")
        print(f"  - model_response.json (模型响应)")
        print(f"  - full_result.json (完整结果)")
        if result["model_response"]:
            print(f"\n模型响应:\n{result['model_response'][:600]}")
        else:
            print(f"\n⚠️ 未收到响应 (等待了 {result['wait_time']}s)")
        print(f"{'=' * 60}")
    else:
        print("\n❌ 测试失败")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n测试中断")
    except Exception as e:
        print(f"\n❌ {e}")
        import traceback
        traceback.print_exc()

#!/usr/bin/env python3
"""
Step 3: SALAMI 结构标注测试
用 SALAMI 音频上传到 Music Flamingo，基于标注内容向模型提问音乐结构问题
"""

import asyncio
import json
import os
from pathlib import Path
from playwright.async_api import async_playwright


SALAMI_AUDIO_DIR = Path(__file__).parent.parent.parent / "datasets" / "salami_audio"
SALAMI_ANNO_DIR = Path(__file__).parent.parent.parent / "datasets" / "salami" / "annotations"


def load_annotation(salami_id):
    """加载并解析 SALAMI 标注，返回功能标签序列"""
    anno_dir = SALAMI_ANNO_DIR / str(salami_id) / "parsed"
    if not anno_dir.exists():
        return None

    # 优先用 textfile1，没有就用 textfile2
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
                return sections
    return None


def build_ground_truth(sections):
    """从标注中提取 ground truth 信息"""
    all_labels = [s["label"] for s in sections]

    # 有功能标签的段落（过滤 no_function）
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


def generate_prompt(ground_truth):
    """根据标注内容生成针对性的 prompt，要求输出具体时间点"""
    prompt = (
        "Analyze the structure of this music piece. "
        "List each section (Intro, Verse, Chorus, Bridge, Solo, Outro, Interlude, etc.) "
        "with its approximate start time in seconds. "
        "Use this format:\n"
        "0s - Intro\n"
        "15s - Verse\n"
        "45s - Chorus\n"
        "...\n"
        "Also note which sections repeat."
    )
    return prompt


def get_available_ids():
    """获取同时有音频和标注的 SALAMI ID 列表"""
    audio_ids = set()
    for f in SALAMI_AUDIO_DIR.iterdir():
        if f.suffix == ".mp3":
            audio_ids.add(f.stem)

    available = []
    for sid in sorted(audio_ids, key=lambda x: int(x)):
        anno = load_annotation(int(sid))
        if anno:
            available.append(int(sid))
    return available


async def get_gradio_frame(page):
    """找到 Gradio iframe"""
    iframes = await page.query_selector_all("iframe")
    for el in iframes:
        src = await el.get_attribute("src") or ""
        if "nvidia-music-flamingo" in src:
            return await el.content_frame()
    return None


async def test_one(salami_id, config, browser):
    """测试单个 SALAMI 音频"""
    audio_path = str(SALAMI_AUDIO_DIR / f"{salami_id}.mp3")
    if not Path(audio_path).exists():
        print(f"  ❌ 音频不存在: {audio_path}")
        return None

    sections = load_annotation(salami_id)
    if not sections:
        print(f"  ❌ 标注不存在: {salami_id}")
        return None

    gt = build_ground_truth(sections)
    prompt = generate_prompt(gt)

    print(f"\n--- SALAMI #{salami_id} ---")
    print(f"  标注: {' → '.join(gt['section_sequence'])}")
    print(f"  段落数: {gt['total_named_segments']}，唯一: {gt['num_unique_sections']}")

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

        # 等待音频完整上传（检查音频播放器或上传状态出现）
        upload_ok = False
        for _ in range(30):  # 最多等 30s
            await asyncio.sleep(1)
            # Gradio 上传完成后会出现 audio 元素或移除 uploading 状态
            audio_el = await frame.query_selector("audio")
            if audio_el:
                upload_ok = True
                break
            # 也检查是否有文件名显示（上传成功的标志）
            upload_indicator = await frame.query_selector(".file-preview, .upload-text, [data-testid='waveform']")
            if upload_indicator:
                upload_ok = True
                break

        if not upload_ok:
            # 兜底：等够 10s 也继续
            print("  ⚠️ 未检测到上传完成标志，等待 10s 后继续")
            await asyncio.sleep(10)
        else:
            print("  ✓ 音频上传完成")
            await asyncio.sleep(2)  # 额外等一下确保稳定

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

        await page.screenshot(path=str(screenshots_dir / f"salami_{salami_id}.png"), full_page=True)

        return {
            "salami_id": salami_id,
            "prompt": prompt,
            "ground_truth": gt,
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
    print("Step 3: SALAMI 音乐结构测试")
    print("=" * 60)

    # 加载配置
    config_path = Path(__file__).parent / "element_config.json"
    if not config_path.exists():
        print("❌ 找不到 element_config.json，请先运行 step2")
        return
    with open(config_path) as f:
        config = json.load(f)

    # 获取可用 ID
    available = get_available_ids()
    print(f"\n可用的 SALAMI 音频+标注: {len(available)} 首")

    if not available:
        print("❌ 没有同时有音频和标注的数据")
        return

    # 先测试 1 首
    test_id = available[0]
    print(f"\n先测试 SALAMI #{test_id}")

    # 显示标注详情
    sections = load_annotation(test_id)
    gt = build_ground_truth(sections)
    print(f"\n标注详情:")
    for s in gt["sections_with_time"]:
        print(f"  {s['time']:>7.1f}s  {s['label']}")
    print(f"\n段落顺序: {' → '.join(gt['section_sequence'])}")
    print(f"段落统计: {gt['section_counts']}")
    print(f"有副歌: {gt['has_chorus']}, 有桥段: {gt['has_bridge']}, 有独奏: {gt['has_solo']}")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        result = await test_one(test_id, config, browser)
        await browser.close()

    if result:
        results_dir = Path(__file__).parent.parent.parent / "results"
        results_dir.mkdir(exist_ok=True)
        
        # 为每个 SALAMI ID 创建独立文件夹
        salami_dir = results_dir / f"salami_{test_id}"
        salami_dir.mkdir(exist_ok=True)
        
        # 1. 保存标注数据
        annotation_file = salami_dir / "annotation.json"
        with open(annotation_file, "w", encoding="utf-8") as f:
            json.dump({
                "salami_id": test_id,
                "ground_truth": result["ground_truth"],
                "source": "SALAMI dataset"
            }, f, indent=2, ensure_ascii=False)
        
        # 2. 保存模型响应
        response_file = salami_dir / "model_response.json"
        with open(response_file, "w", encoding="utf-8") as f:
            json.dump({
                "salami_id": test_id,
                "prompt": result["prompt"],
                "response": result["model_response"],
                "wait_time": result["wait_time"],
                "success": result["success"]
            }, f, indent=2, ensure_ascii=False)
        
        # 3. 保存完整结果（兼容旧格式）
        full_result_file = salami_dir / "full_result.json"
        with open(full_result_file, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        print(f"\n{'=' * 60}")
        print(f"结果已保存到: {salami_dir}/")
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

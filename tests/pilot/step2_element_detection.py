#!/usr/bin/env python3
"""
Step 2: 页面元素识别
识别上传按钮、输入框等关键元素

这一步需要使用 Google Chrome MCP 来辅助识别元素
"""

import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright


async def detect_elements():
    """检测页面关键元素"""
    print("=" * 60)
    print("Step 2: 页面元素识别")
    print("=" * 60)
    
    screenshots_dir = Path("screenshots")
    screenshots_dir.mkdir(exist_ok=True)
    
    async with async_playwright() as p:
        print("\n1. 启动浏览器...")
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        print("2. 访问 Music Flamingo 网站...")
        await page.goto("https://musicflamingo.org/", wait_until="networkidle")
        await asyncio.sleep(3)
        
        elements_found = {}
        
        print("\n3. 查找文件上传元素...")
        # 尝试多种选择器
        file_selectors = [
            'input[type="file"]',
            'input[accept*="audio"]',
            '[role="button"]:has-text("upload")',
            'button:has-text("upload")',
            '.upload-button',
            '#file-upload'
        ]
        
        for selector in file_selectors:
            try:
                element = await page.query_selector(selector)
                if element:
                    print(f"   ✓ 找到文件上传元素: {selector}")
                    elements_found['file_upload'] = selector
                    
                    # 截图标记
                    await element.scroll_into_view_if_needed()
                    await page.screenshot(
                        path=str(screenshots_dir / "step2_file_upload.png")
                    )
                    break
            except Exception as e:
                continue
        
        if 'file_upload' not in elements_found:
            print("   ✗ 未找到文件上传元素")
        
        print("\n4. 查找 Prompt 输入框...")
        prompt_selectors = [
            'textarea',
            'input[type="text"]',
            '[placeholder*="prompt"]',
            '[placeholder*="question"]',
            '.prompt-input',
            '#prompt'
        ]
        
        for selector in prompt_selectors:
            try:
                element = await page.query_selector(selector)
                if element:
                    print(f"   ✓ 找到 Prompt 输入框: {selector}")
                    elements_found['prompt_input'] = selector
                    
                    await element.scroll_into_view_if_needed()
                    await page.screenshot(
                        path=str(screenshots_dir / "step2_prompt_input.png")
                    )
                    break
            except Exception as e:
                continue
        
        if 'prompt_input' not in elements_found:
            print("   ✗ 未找到 Prompt 输入框")
        
        print("\n5. 查找提交按钮...")
        submit_selectors = [
            'button[type="submit"]',
            'button:has-text("analyze")',
            'button:has-text("submit")',
            'button:has-text("send")',
            '.submit-button',
            '#submit'
        ]
        
        for selector in submit_selectors:
            try:
                element = await page.query_selector(selector)
                if element:
                    text = await element.text_content()
                    print(f"   ✓ 找到提交按钮: {selector} (文本: {text})")
                    elements_found['submit_button'] = selector
                    
                    await element.scroll_into_view_if_needed()
                    await page.screenshot(
                        path=str(screenshots_dir / "step2_submit_button.png")
                    )
                    break
            except Exception as e:
                continue
        
        if 'submit_button' not in elements_found:
            print("   ✗ 未找到提交按钮")
        
        print("\n6. 查找结果显示区域...")
        result_selectors = [
            '.result',
            '.output',
            '.response',
            '#result',
            '[role="status"]',
            '.analysis-result'
        ]
        
        for selector in result_selectors:
            try:
                element = await page.query_selector(selector)
                if element:
                    print(f"   ✓ 找到结果显示区域: {selector}")
                    elements_found['result_area'] = selector
                    break
            except Exception as e:
                continue
        
        if 'result_area' not in elements_found:
            print("   ✗ 未找到结果显示区域（可能需要提交后才出现）")
        
        print("\n7. 查找加载/等待指示器...")
        loading_selectors = [
            '.loading',
            '.spinner',
            '[role="progressbar"]',
            '.progress',
            '#loading'
        ]
        
        for selector in loading_selectors:
            try:
                element = await page.query_selector(selector)
                if element:
                    print(f"   ✓ 找到加载指示器: {selector}")
                    elements_found['loading_indicator'] = selector
                    break
            except Exception as e:
                continue
        
        if 'loading_indicator' not in elements_found:
            print("   ✗ 未找到加载指示器")
        
        # 保存元素信息
        config_path = Path("element_config.json")
        with open(config_path, 'w') as f:
            json.dump(elements_found, f, indent=2)
        
        print(f"\n8. 元素配置已保存到: {config_path}")
        
        # 打印所有找到的元素
        print("\n" + "=" * 60)
        print("找到的元素:")
        print("=" * 60)
        for key, value in elements_found.items():
            print(f"  {key}: {value}")
        
        print("\n等待 5 秒以便观察...")
        await asyncio.sleep(5)
        
        await browser.close()
        
        print("\n" + "=" * 60)
        print("✓ Step 2 完成！")
        print("=" * 60)
        print(f"\n找到 {len(elements_found)} 个关键元素")
        
        if len(elements_found) < 3:
            print("\n⚠️  警告: 找到的元素较少，可能需要手动检查页面结构")
            print("   建议: 使用 Google Chrome MCP 来辅助识别元素")


if __name__ == "__main__":
    try:
        asyncio.run(detect_elements())
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
    except Exception as e:
        print(f"\n\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

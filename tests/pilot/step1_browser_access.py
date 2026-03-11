#!/usr/bin/env python3
"""
Step 1: 浏览器访问测试
测试能否正常访问 Music Flamingo 网站
"""

import asyncio
from pathlib import Path
from playwright.async_api import async_playwright


async def test_browser_access():
    """测试浏览器访问"""
    print("=" * 60)
    print("Step 1: 浏览器访问测试")
    print("=" * 60)
    
    # 创建截图目录
    screenshots_dir = Path("screenshots")
    screenshots_dir.mkdir(exist_ok=True)
    
    async with async_playwright() as p:
        print("\n1. 启动浏览器...")
        browser = await p.chromium.launch(headless=False)  # 非无头模式，可以看到浏览器
        page = await browser.new_page()
        
        print("2. 访问 Music Flamingo 网站...")
        url = "https://musicflamingo.org/"
        await page.goto(url, wait_until="networkidle")
        
        print("3. 等待页面加载...")
        await asyncio.sleep(3)
        
        # 获取页面标题
        title = await page.title()
        print(f"4. 页面标题: {title}")
        
        # 截图
        screenshot_path = screenshots_dir / "step1_homepage.png"
        await page.screenshot(path=str(screenshot_path), full_page=True)
        print(f"5. 截图已保存: {screenshot_path}")
        
        # 检查页面内容
        content = await page.content()
        print(f"6. 页面内容长度: {len(content)} 字符")
        
        # 查找关键元素
        print("\n7. 查找关键元素...")
        
        # 查找标题
        try:
            heading = await page.query_selector("h1")
            if heading:
                heading_text = await heading.text_content()
                print(f"   ✓ 找到主标题: {heading_text}")
        except Exception as e:
            print(f"   ✗ 未找到主标题: {e}")
        
        # 查找 demo 按钮或链接
        try:
            demo_button = await page.query_selector("text=/demo/i")
            if demo_button:
                print(f"   ✓ 找到 Demo 按钮")
        except Exception as e:
            print(f"   ✗ 未找到 Demo 按钮: {e}")
        
        print("\n8. 等待 5 秒以便观察...")
        await asyncio.sleep(5)
        
        await browser.close()
        
        print("\n" + "=" * 60)
        print("✓ Step 1 完成！")
        print("=" * 60)
        print(f"\n结果:")
        print(f"  - 页面标题: {title}")
        print(f"  - 截图: {screenshot_path}")
        print(f"  - 页面可访问: ✓")


if __name__ == "__main__":
    try:
        asyncio.run(test_browser_access())
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
    except Exception as e:
        print(f"\n\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

#!/usr/bin/env python3
"""
分析 Music Flamingo 页面结构
使用 Playwright 深度分析页面元素
"""

import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright


async def analyze_page():
    """深度分析页面结构"""
    print("=" * 60)
    print("Music Flamingo 页面结构分析")
    print("=" * 60)
    
    async with async_playwright() as p:
        print("\n1. 启动浏览器...")
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        print("2. 访问网站...")
        await page.goto("https://musicflamingo.org/", wait_until="networkidle")
        await asyncio.sleep(5)
        
        print("\n3. 分析页面结构...")
        
        # 获取所有交互元素
        print("\n--- 所有 input 元素 ---")
        inputs = await page.query_selector_all("input")
        for i, inp in enumerate(inputs):
            inp_type = await inp.get_attribute("type")
            inp_id = await inp.get_attribute("id")
            inp_class = await inp.get_attribute("class")
            inp_name = await inp.get_attribute("name")
            inp_placeholder = await inp.get_attribute("placeholder")
            print(f"{i+1}. type={inp_type}, id={inp_id}, class={inp_class}, name={inp_name}, placeholder={inp_placeholder}")
        
        print("\n--- 所有 textarea 元素 ---")
        textareas = await page.query_selector_all("textarea")
        for i, ta in enumerate(textareas):
            ta_id = await ta.get_attribute("id")
            ta_class = await ta.get_attribute("class")
            ta_placeholder = await ta.get_attribute("placeholder")
            print(f"{i+1}. id={ta_id}, class={ta_class}, placeholder={ta_placeholder}")
        
        print("\n--- 所有 button 元素 ---")
        buttons = await page.query_selector_all("button")
        for i, btn in enumerate(buttons):
            btn_type = await btn.get_attribute("type")
            btn_id = await btn.get_attribute("id")
            btn_class = await btn.get_attribute("class")
            btn_text = await btn.text_content()
            print(f"{i+1}. type={btn_type}, id={btn_id}, class={btn_class}, text={btn_text[:50] if btn_text else None}")
        
        print("\n--- 所有包含 'upload' 的元素 ---")
        upload_elements = await page.query_selector_all("[class*='upload'], [id*='upload'], [data-*='upload']")
        for i, elem in enumerate(upload_elements):
            tag = await elem.evaluate("el => el.tagName")
            elem_id = await elem.get_attribute("id")
            elem_class = await elem.get_attribute("class")
            print(f"{i+1}. tag={tag}, id={elem_id}, class={elem_class}")
        
        print("\n--- 所有包含 'file' 的元素 ---")
        file_elements = await page.query_selector_all("[class*='file'], [id*='file']")
        for i, elem in enumerate(file_elements):
            tag = await elem.evaluate("el => el.tagName")
            elem_id = await elem.get_attribute("id")
            elem_class = await elem.get_attribute("class")
            print(f"{i+1}. tag={tag}, id={elem_id}, class={elem_class}")
        
        print("\n--- 所有包含 'demo' 的元素 ---")
        demo_elements = await page.query_selector_all("[class*='demo'], [id*='demo']")
        for i, elem in enumerate(demo_elements):
            tag = await elem.evaluate("el => el.tagName")
            elem_id = await elem.get_attribute("id")
            elem_class = await elem.get_attribute("class")
            elem_text = await elem.text_content()
            print(f"{i+1}. tag={tag}, id={elem_id}, class={elem_class}, text={elem_text[:50] if elem_text else None}")
        
        print("\n4. 查找可能的 Demo 入口...")
        # 查找 "Try Live Demo" 或类似的按钮
        demo_links = await page.query_selector_all("a, button")
        for link in demo_links:
            text = await link.text_content()
            if text and any(keyword in text.lower() for keyword in ['demo', 'try', 'test', 'upload']):
                href = await link.get_attribute("href")
                print(f"   找到: {text.strip()} -> {href}")
        
        print("\n5. 检查是否需要点击进入 Demo 页面...")
        # 尝试找到并点击 Demo 按钮
        try:
            demo_button = await page.query_selector("text=/try.*demo/i")
            if demo_button:
                print("   找到 Demo 按钮，点击进入...")
                await demo_button.click()
                await asyncio.sleep(5)
                
                print("\n6. 重新分析 Demo 页面...")
                
                # 重新查找元素
                print("\n--- Demo 页面的 input 元素 ---")
                inputs = await page.query_selector_all("input")
                for i, inp in enumerate(inputs):
                    inp_type = await inp.get_attribute("type")
                    inp_id = await inp.get_attribute("id")
                    inp_class = await inp.get_attribute("class")
                    print(f"{i+1}. type={inp_type}, id={inp_id}, class={inp_class}")
                
                print("\n--- Demo 页面的 textarea 元素 ---")
                textareas = await page.query_selector_all("textarea")
                for i, ta in enumerate(textareas):
                    ta_id = await ta.get_attribute("id")
                    ta_class = await ta.get_attribute("class")
                    ta_placeholder = await ta.get_attribute("placeholder")
                    print(f"{i+1}. id={ta_id}, class={ta_class}, placeholder={ta_placeholder}")
                
                print("\n--- Demo 页面的 button 元素 ---")
                buttons = await page.query_selector_all("button")
                for i, btn in enumerate(buttons):
                    btn_text = await btn.text_content()
                    btn_class = await btn.get_attribute("class")
                    print(f"{i+1}. text={btn_text[:50] if btn_text else None}, class={btn_class}")
                
                # 截图
                await page.screenshot(path="screenshots/demo_page.png", full_page=True)
                print("\n   Demo 页面截图已保存: screenshots/demo_page.png")
        except Exception as e:
            print(f"   未找到 Demo 按钮或点击失败: {e}")
        
        print("\n7. 保存页面 HTML...")
        html = await page.content()
        with open("page_source.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("   页面源码已保存: page_source.html")
        
        print("\n8. 等待 10 秒以便手动观察...")
        print("   请在浏览器中手动查看页面结构")
        await asyncio.sleep(10)
        
        await browser.close()
        
        print("\n" + "=" * 60)
        print("✓ 分析完成！")
        print("=" * 60)
        print("\n请查看:")
        print("  - screenshots/demo_page.png")
        print("  - page_source.html")
        print("\n根据上面的输出，手动创建 element_config.json")


if __name__ == "__main__":
    try:
        asyncio.run(analyze_page())
    except KeyboardInterrupt:
        print("\n\n分析被用户中断")
    except Exception as e:
        print(f"\n\n❌ 分析失败: {e}")
        import traceback
        traceback.print_exc()

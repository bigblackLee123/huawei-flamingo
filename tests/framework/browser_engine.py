#!/usr/bin/env python3
"""
浏览器引擎 - 封装 Playwright 操作
从 pilot 测试中提取的通用浏览器交互逻辑
"""

import asyncio
import json
from pathlib import Path
from typing import Optional, Dict, Any
from playwright.async_api import async_playwright, Browser, Page, Frame


class BrowserEngine:
    """封装与 Music Flamingo HuggingFace Space 的浏览器交互"""

    def __init__(self, element_config: Dict[str, str], headless: bool = False):
        self.config = element_config
        self.headless = headless
        self._playwright = None
        self._browser = None
        # 持久化用户数据目录，保持登录状态
        self._user_data_dir = Path(__file__).parent.parent.parent / ".browser_profile"

    async def start(self):
        self._playwright = await async_playwright().start()
        self._user_data_dir.mkdir(parents=True, exist_ok=True)
        # 使用持久化上下文，保留 cookie 和登录状态
        self._browser = await self._playwright.chromium.launch_persistent_context(
            user_data_dir=str(self._user_data_dir),
            headless=self.headless,
        )

    async def stop(self):
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    async def __aenter__(self):
        await self.start()
        return self

    async def __aexit__(self, *exc):
        await self.stop()

    async def login_interactive(self):
        """打开 HuggingFace 登录页面，等你手动登录完成后按 Enter"""
        page = await self._browser.new_page()
        await page.goto("https://huggingface.co/login", wait_until="networkidle")
        print("\n" + "=" * 50)
        print("请在浏览器中登录 HuggingFace 账号")
        print("登录完成后回到终端按 Enter 继续...")
        print("=" * 50)
        input()
        await page.close()
        print("✓ 登录状态已保存，后续运行会自动复用\n")

    async def _get_gradio_frame(self, page: Page) -> Optional[Frame]:
        """找到 Gradio iframe"""
        iframes = await page.query_selector_all("iframe")
        for el in iframes:
            src = await el.get_attribute("src") or ""
            if "nvidia-music-flamingo" in src:
                return await el.content_frame()
        return None

    async def submit_audio(
        self,
        audio_path: str,
        prompt: str,
        wait_timeout: int = 180,
        screenshot_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        上传音频、提交 prompt、等待结果

        Returns:
            {"response": str|None, "wait_time": int, "success": bool, "error": str|None}
        """
        page = await self._browser.new_page()
        try:
            return await self._do_submit(page, audio_path, prompt, wait_timeout, screenshot_path)
        except Exception as e:
            return {"response": None, "wait_time": 0, "success": False, "error": str(e)}
        finally:
            await page.close()

    async def _do_submit(
        self,
        page: Page,
        audio_path: str,
        prompt: str,
        wait_timeout: int,
        screenshot_path: Optional[str],
    ) -> Dict[str, Any]:
        """实际的提交逻辑"""
        # 1. 打开页面
        print("  ⏳ 打开 HuggingFace Space...")
        await page.goto(self.config["demo_url"], wait_until="domcontentloaded", timeout=60000)
        print("  ⏳ 等待 Gradio 加载 (15s)...")
        await asyncio.sleep(15)

        frame = await self._get_gradio_frame(page)
        if not frame:
            return {"response": None, "wait_time": 0, "success": False, "error": "找不到 Gradio iframe"}
        print("  ✓ 找到 Gradio iframe")

        # 2. 上传音频
        file_input = await frame.query_selector(self.config["file_input"])
        if not file_input:
            return {"response": None, "wait_time": 0, "success": False, "error": "找不到文件上传元素"}
        print(f"  ⏳ 上传音频: {Path(audio_path).name}")
        await file_input.set_input_files(audio_path)

        # 等待上传完成
        upload_ok = False
        for i in range(30):
            await asyncio.sleep(1)
            audio_el = await frame.query_selector("audio")
            if audio_el:
                upload_ok = True
                break
        if not upload_ok:
            print("  ⚠️ 未检测到上传完成，额外等待 10s...")
            await asyncio.sleep(10)
        else:
            print(f"  ✓ 上传完成 ({i+1}s)")
            await asyncio.sleep(2)

        # 3. 输入 prompt
        prompt_input = await frame.query_selector(self.config["prompt_input"])
        if not prompt_input:
            return {"response": None, "wait_time": 0, "success": False, "error": "找不到 prompt 输入框"}
        await prompt_input.fill(prompt)
        await asyncio.sleep(1)
        print("  ✓ Prompt 已填入")

        # 4. 提交
        submit_btn = await frame.query_selector(self.config["submit_button"])
        if not submit_btn:
            return {"response": None, "wait_time": 0, "success": False, "error": "找不到提交按钮"}
        await submit_btn.click()
        print("  ✓ 已提交，等待模型响应...")

        # 5. 等待结果
        result_text = None
        waited = 0
        while waited < wait_timeout:
            await asyncio.sleep(5)
            waited += 5
            try:
                result_el = await frame.query_selector(self.config["result_textarea"])
                if result_el:
                    text = await result_el.input_value()
                    if text and len(text.strip()) > 5 and "will appear here" not in text.lower():
                        result_text = text.strip()
                        print(f"  ✓ 收到响应 ({waited}s)")
                        break
            except Exception:
                pass
            if waited % 30 == 0:
                print(f"  ⏳ 等待中... {waited}s/{wait_timeout}s")

        # 6. 截图
        if screenshot_path:
            Path(screenshot_path).parent.mkdir(parents=True, exist_ok=True)
            await page.screenshot(path=screenshot_path, full_page=True)

        return {
            "response": result_text,
            "wait_time": waited,
            "success": result_text is not None,
            "error": None if result_text else f"等待 {waited}s 未收到响应",
        }

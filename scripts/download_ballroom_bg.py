#!/usr/bin/env python3
"""
Ballroom 数据集后台下载脚本
支持断点续传、进度保存、后台运行
"""

import os
import sys
import json
import time
import tarfile
import hashlib
import requests
from pathlib import Path
from datetime import datetime


DATASET_DIR = Path(__file__).parent.parent / "datasets" / "ballroom"
AUDIO_URL = "http://mtg.upf.edu/ismir2004/contest/tempoContest/data1.tar.gz"
EXPECTED_MD5 = "2872a3e52070bc342a4510a95e2fa0b8"
PROGRESS_FILE = DATASET_DIR / ".download_progress.json"


def load_progress():
    """加载下载进度"""
    if PROGRESS_FILE.exists():
        with open(PROGRESS_FILE) as f:
            return json.load(f)
    return {
        "tar_downloaded": False,
        "tar_verified": False,
        "extracted_files": [],
        "total_to_extract": 0,
        "started_at": None,
        "completed_at": None
    }


def save_progress(progress):
    """保存下载进度"""
    PROGRESS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(PROGRESS_FILE, "w") as f:
        json.dump(progress, f, indent=2)


def verify_md5(filepath):
    """验证文件 MD5"""
    md5 = hashlib.md5()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            md5.update(chunk)
    return md5.hexdigest()


def download_tar(tar_path, resume=True):
    """下载 tar.gz 文件，支持断点续传"""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 开始下载音频压缩包...")
    
    headers = {}
    mode = "wb"
    downloaded = 0
    
    if resume and tar_path.exists():
        downloaded = tar_path.stat().st_size
        headers["Range"] = f"bytes={downloaded}-"
        mode = "ab"
        print(f"  检测到已下载 {downloaded / 1024 / 1024:.1f} MB，继续下载")
    
    try:
        resp = requests.get(AUDIO_URL, headers=headers, stream=True, timeout=30)
        total = int(resp.headers.get("content-length", 0)) + downloaded
        
        with open(tar_path, mode) as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)
                downloaded += len(chunk)
                
                # 每 10MB 打印一次进度
                if downloaded % (10 * 1024 * 1024) < 8192:
                    print(f"  进度: {downloaded / 1024 / 1024:.1f} / {total / 1024 / 1024:.1f} MB ({downloaded * 100 / total:.1f}%)")
        
        print(f"  ✓ 下载完成: {downloaded / 1024 / 1024:.1f} MB")
        return True
    
    except Exception as e:
        print(f"  ✗ 下载出错: {e}")
        print(f"  已下载: {downloaded / 1024 / 1024:.1f} MB，可重新运行继续下载")
        return False


def extract_audio(tar_path, num_files=698, progress=None):
    """解压音频文件"""
    if progress is None:
        progress = load_progress()
    
    extracted = set(progress.get("extracted_files", []))
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 开始解压音频文件...")
    print(f"  目标: {num_files} 个文件")
    print(f"  已完成: {len(extracted)} 个")
    
    try:
        with tarfile.open(tar_path, "r:gz") as tar:
            members = [m for m in tar.getmembers() if m.name.endswith(".wav")]
            total = min(num_files, len(members))
            progress["total_to_extract"] = total
            
            for i, member in enumerate(members[:num_files]):
                if member.name in extracted:
                    continue
                
                tar.extract(member, DATASET_DIR)
                extracted.add(member.name)
                progress["extracted_files"] = list(extracted)
                
                # 每 10 个文件保存一次进度
                if len(extracted) % 10 == 0:
                    save_progress(progress)
                    print(f"  进度: {len(extracted)} / {total} ({len(extracted) * 100 / total:.1f}%)")
            
            save_progress(progress)
            print(f"  ✓ 解压完成: {len(extracted)} 个文件")
            return True
    
    except Exception as e:
        print(f"  ✗ 解压出错: {e}")
        save_progress(progress)
        return False


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Ballroom 数据集后台下载")
    parser.add_argument("-n", "--num", type=int, default=698, help="下载音频数量（默认全部 698）")
    parser.add_argument("--resume", action="store_true", help="从上次中断处继续")
    parser.add_argument("--reset", action="store_true", help="重置进度，重新开始")
    parser.add_argument("--status", action="store_true", help="查看下载状态")
    args = parser.parse_args()
    
    DATASET_DIR.mkdir(parents=True, exist_ok=True)
    tar_path = DATASET_DIR / "data1.tar.gz"
    
    # 查看状态
    if args.status:
        progress = load_progress()
        print("=" * 60)
        print("Ballroom 下载状态")
        print("=" * 60)
        print(f"压缩包下载: {'✓' if progress.get('tar_downloaded') else '✗'}")
        print(f"文件验证: {'✓' if progress.get('tar_verified') else '✗'}")
        print(f"已解压: {len(progress.get('extracted_files', []))} / {progress.get('total_to_extract', 0)}")
        if progress.get("started_at"):
            print(f"开始时间: {progress['started_at']}")
        if progress.get("completed_at"):
            print(f"完成时间: {progress['completed_at']}")
        print("=" * 60)
        return
    
    # 重置进度
    if args.reset:
        if PROGRESS_FILE.exists():
            PROGRESS_FILE.unlink()
        print("✓ 进度已重置")
        return
    
    # 加载进度
    progress = load_progress()
    if not progress.get("started_at"):
        progress["started_at"] = datetime.now().isoformat()
    
    print("=" * 60)
    print("Ballroom 数据集后台下载")
    print("=" * 60)
    print(f"目标: {args.num} 个音频文件")
    print(f"保存位置: {DATASET_DIR}")
    print("=" * 60)
    
    # 1. 下载压缩包
    if not progress.get("tar_downloaded"):
        if download_tar(tar_path, resume=args.resume):
            progress["tar_downloaded"] = True
            save_progress(progress)
        else:
            print("\n下载未完成，可运行以下命令继续:")
            print(f"  python {sys.argv[0]} --resume -n {args.num}")
            return
    else:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] 压缩包已下载")
    
    # 2. 验证 MD5
    if not progress.get("tar_verified"):
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 验证文件完整性...")
        actual_md5 = verify_md5(tar_path)
        if actual_md5 == EXPECTED_MD5:
            print("  ✓ 文件完整")
            progress["tar_verified"] = True
            save_progress(progress)
        else:
            print(f"  ✗ MD5 不匹配")
            print(f"    预期: {EXPECTED_MD5}")
            print(f"    实际: {actual_md5}")
            print("  请删除文件后重新下载:")
            print(f"    rm {tar_path}")
            return
    else:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] 文件已验证")
    
    # 3. 解压音频
    if len(progress.get("extracted_files", [])) < args.num:
        if extract_audio(tar_path, args.num, progress):
            progress["completed_at"] = datetime.now().isoformat()
            save_progress(progress)
            print(f"\n{'=' * 60}")
            print("✓ 全部完成！")
            print(f"音频位置: {DATASET_DIR}/BallroomData/")
            print(f"标注位置: {DATASET_DIR}/BallroomAnnotations/")
            print(f"{'=' * 60}")
        else:
            print("\n解压未完成，可运行以下命令继续:")
            print(f"  python {sys.argv[0]} --resume -n {args.num}")
    else:
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 音频已全部解压")
        print(f"✓ 下载完成: {len(progress['extracted_files'])} 个文件")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n下载已中断，进度已保存")
        print("运行以下命令继续:")
        print(f"  python {sys.argv[0]} --resume")
    except Exception as e:
        print(f"\n✗ 错误: {e}")
        import traceback
        traceback.print_exc()

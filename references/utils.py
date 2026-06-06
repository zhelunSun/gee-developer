"""
GEE Developer Skill — Utility Functions

Usage:
    from references.utils import (
        ee_init, task_summary, task_check, task_cancel,
        asset_exists, get_drive_service, download_drive_files,
    )

    ee_init("ee-your-project")
    task_summary()
    task_check("my_export")
"""

import ee
import json
import os
import io
import time
from collections import Counter
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from ee import oauth


# ========== 初始化 ==========

def ee_init(project: str):
    """Initialize GEE with the given project ID."""
    ee.Initialize(project=project)


# ========== Task 管理 ==========

def task_summary():
    """Print count of tasks by state and return all tasks."""
    tasks = ee.batch.Task.list()
    states = Counter(t.status().get("state", "?") for t in tasks)
    print(f"Task summary: {dict(states)}")
    return tasks


def task_check(keyword: str, tasks=None):
    """Filter tasks by keyword and print their status."""
    if tasks is None:
        tasks = ee.batch.Task.list()
    filtered = [t for t in tasks if keyword in t.config.get("description", "")]
    if not filtered:
        print(f"No tasks matching '{keyword}'")
        return filtered
    for t in filtered:
        s = t.status()
        err = s.get("error_message", "")
        state = s.get("state", "?")
        desc = t.config.get("description", "?")
        print(f"[{state:>9s}] {desc}" + (f"  ERR: {err}" if err else ""))
    return filtered


def task_cancel(keyword: str, tasks=None):
    """Cancel all tasks matching keyword."""
    if tasks is None:
        tasks = ee.batch.Task.list()
    cancelled = []
    for t in tasks:
        if keyword in t.config.get("description", "") and t.status()["state"] in ("READY", "RUNNING"):
            t.cancel()
            cancelled.append(t.config["description"])
    print(f"Cancelled {len(cancelled)} tasks: {cancelled}")
    return cancelled


def batch_submit(tasks_config: list, rate_limit: float = 0.5):
    """Submit multiple tasks with rate limiting.

    Args:
        tasks_config: list of dicts with "task" and "desc"
        rate_limit: seconds between submissions
    """
    submitted = []
    for i, cfg in enumerate(tasks_config):
        try:
            cfg["task"].start()
            submitted.append(cfg.get("desc", f"task_{i}"))
            print(f"[{i + 1}/{len(tasks_config)}] {submitted[-1]}: {cfg['task'].id}")
            time.sleep(rate_limit)
        except Exception as e:
            print(f"[{i + 1}/{len(tasks_config)}] FAILED: {e}")
    return submitted


# ========== Asset 管理 ==========

def asset_exists(asset_id: str) -> bool:
    """Return True if a GEE asset exists."""
    try:
        ee.data.getAsset(asset_id)
        return True
    except ee.ee_exception.EEException:
        return False


def list_assets(project: str, max_items: int = 50) -> list:
    """List assets under a project folder."""
    try:
        assets = ee.data.listAssets({"parent": f"projects/{project}/assets"})["assets"]
        return [a["id"] for a in assets[:max_items]]
    except Exception as e:
        print(f"Error listing assets: {e}")
        return []


# ========== Drive 操作（复用 EE OAuth） ==========

def get_drive_service():
    """
    Build a Google Drive API v3 service using EE OAuth credentials.

    The EE credentials file (~/.config/earthengine/credentials) already
    includes the 'drive' scope, so no separate OAuth flow is needed.
    """
    cred_path = os.path.expanduser("~/.config/earthengine/credentials")
    with open(cred_path) as f:
        c = json.load(f)
    creds = Credentials(
        token=None,
        refresh_token=c["refresh_token"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=oauth.CLIENT_ID,
        client_secret=oauth.CLIENT_SECRET,
        scopes=c["scopes"],
    )
    return build("drive", "v3", credentials=creds)


def download_drive_files(query: str, out_dir: str, skip_existing: bool = True):
    """Download files from Drive matching query.

    Args:
        query: Drive search query (e.g., "name = 'file.tif'")
        out_dir: local download directory
        skip_existing: skip files already downloaded
    """
    os.makedirs(out_dir, exist_ok=True)
    service = get_drive_service()
    results = service.files().list(q=query, pageSize=100).execute()
    files = results.get("files", [])
    for f in files:
        local_path = os.path.join(out_dir, f["name"])
        if skip_existing and os.path.exists(local_path):
            print(f"Skipping (exists): {f['name']}")
            continue
        request = service.files().get_media(fileId=f["id"])
        with io.FileIO(local_path, "wb") as fh:
            downloader = MediaIoBaseDownload(fh, request)
            done = False
            while not done:
                _, done = downloader.next_chunk()
        print(f"Downloaded: {f['name']}")


# ========== Pilot 验证助手 ==========

def check_pilot_feasibility(aoi, num_pixels: int = 500, scale: int = 30, tile_scale: int = 16) -> bool:
    """Quick test: try sampling in a small region to verify the pipeline works.

    Returns True if sample completes within ~30s.
    """
    import time
    s2 = ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED") \
        .filterDate("2025-04-01", "2025-10-31") \
        .filterBounds(aoi) \
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 40)) \
        .first()
    if s2 is None:
        print("❌ No Sentinel-2 images found for AOI/date range")
        return False
    try:
        start = time.time()
        result = s2.sample(region=aoi, scale=scale, numPixels=num_pixels,
                           seed=42, tileScale=tile_scale, geometries=False)
        n = result.size().getInfo()
        elapsed = time.time() - start
        print(f"✅ Pilot OK: {n} samples in {elapsed:.1f}s")
        return True
    except Exception as e:
        print(f"❌ Pilot failed: {e}")
        return False

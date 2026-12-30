import os
import sys
import json
import time
import urllib.request
import urllib.parse
import concurrent.futures

PROJECT_DIR = "/Users/geir/Downloads/AI/bluefruit/projects/mitochondria_drama"
BUILD_DIR = os.path.join(PROJECT_DIR, "build")
AI_VIDEOS_DIR = os.path.join(BUILD_DIR, "ai_videos")
os.makedirs(AI_VIDEOS_DIR, exist_ok=True)

API_KEY = "a2a04e8a92424de8c6fe2342fb2a8893.nKpnnSSBX1NMkCE3"
SUBMIT_URL = "https://open.bigmodel.cn/api/paas/v4/videos/generations"
QUERY_BASE_URL = "https://open.bigmodel.cn/api/paas/v4/async-result/"

with open(os.path.join(PROJECT_DIR, "mitochondria_shots.json"), "r", encoding="utf-8") as f:
    SHOTS = json.load(f)

def submit_task(prompt, max_retries=10):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = json.dumps({
        "model": "cogvideox-flash",
        "prompt": prompt
    }).encode("utf-8")
    
    for attempt in range(max_retries):
        req = urllib.request.Request(SUBMIT_URL, data=payload, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                task_id = data.get("id")
                if task_id:
                    return task_id
                else:
                    print(f"    Unexpected response: {data}")
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="ignore")
            print(f"    HTTP {e.code} on submit (attempt {attempt+1}): {err_body}")
            if e.code == 429:
                time.sleep(12)
            else:
                time.sleep(3)
        except Exception as e:
            print(f"    Submit error (attempt {attempt+1}): {e}")
            time.sleep(3)
    return None

def poll_task(task_id, timeout=300):
    headers = {"Authorization": f"Bearer {API_KEY}"}
    start = time.time()
    url = urllib.parse.urljoin(QUERY_BASE_URL, task_id)
    
    while time.time() - start < timeout:
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                status = data.get("task_status")
                if status == "SUCCESS":
                    video_results = data.get("video_result", [])
                    if video_results:
                        return video_results[0].get("url")
                    return None
                elif status == "FAIL":
                    print(f"    Task {task_id} failed: {data}")
                    return None
        except Exception as e:
            pass
        time.sleep(6)
    return None

def process_shot(shot):
    shot_id = shot["id"]
    output_mp4 = os.path.join(AI_VIDEOS_DIR, f"{shot_id}_raw.mp4")
    if os.path.exists(output_mp4) and os.path.getsize(output_mp4) > 100000:
        print(f"⚡ [{shot_id}] 原始视频已存在，跳过生成: {output_mp4}")
        return shot_id, output_mp4
        
    print(f"🚀 [{shot_id}] 提交 CogVideoX 任务: {shot['prompt'][:60]}...")
    task_id = submit_task(shot["prompt"])
    if not task_id:
        print(f"❌ [{shot_id}] 提交失败")
        return shot_id, None
        
    print(f"⏳ [{shot_id}] 任务已提交 (ID: {task_id})，等待 GPU 集群渲染...")
    video_url = poll_task(task_id)
    if not video_url:
        print(f"❌ [{shot_id}] 渲染失败或超时")
        return shot_id, None
        
    print(f"📥 [{shot_id}] 正在下载 GPU 渲染视频: {video_url} ...")
    urllib.request.urlretrieve(video_url, output_mp4)
    print(f"✅ [{shot_id}] 视频已保存 ({os.path.getsize(output_mp4)/1024/1024:.2f} MB)")
    return shot_id, output_mp4

def main():
    print("🎬 开始并行调度 4 组线粒体微观 AI 电影级分镜生成...")
    # Max concurrency 2 to avoid 429 rate limit
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        futures = [executor.submit(process_shot, shot) for shot in SHOTS]
        for f in concurrent.futures.as_completed(futures):
            shot_id, res = f.result()
            print(f"--- 分镜 {shot_id} 完成: {res} ---")

if __name__ == "__main__":
    main()

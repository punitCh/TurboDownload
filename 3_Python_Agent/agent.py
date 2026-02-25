import requests
import json
import os
import asyncio
import aiohttp
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
from langchain_core.tools import tool
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["*"],
    allow_headers=["*"],
)

class DownloadRequest(BaseModel):
    url: str

BROWSER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# ---------------------------------------------------------
# 📡 THE BROADCASTER (Sends live updates to .NET)
# ---------------------------------------------------------
def report_progress(task_id: str, percent: int):
    try:
        headers = {'Content-Type': 'application/json'}
        # Pinging the new PUT endpoint you just made in C#!
        requests.put(
            f"http://127.0.0.1:5215/api/download/{task_id}/progress", 
            data=json.dumps(percent), 
            headers=headers
        )
    except Exception:
        pass # Ignore errors so we don't accidentally pause the download

# ---------------------------------------------------------
# 🏋️ THE MUSCLE: STREAMING MULTI-THREADING 
# ---------------------------------------------------------
async def download_chunk(url, start_byte, end_byte, chunk_num, filename, task_id, progress_state):
    headers = {**BROWSER_HEADERS, 'Range': f'bytes={start_byte}-{end_byte}'}
    
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as session:
        async with session.get(url, headers=headers) as response:
            with open(f"{filename}.part{chunk_num}", "wb") as f:
                
                # NEW: Download in 64KB streams so we can count the bytes live!
                async for chunk in response.content.iter_chunked(64 * 1024):
                    f.write(chunk)
                    
                    # Add the new bytes to our shared memory tracker
                    progress_state["downloaded"] += len(chunk)
                    current_percent = int((progress_state["downloaded"] / progress_state["total"]) * 100)
                    
                    # Only ping .NET if the percentage actually went up a full 1% (prevents spam)
                    if current_percent > progress_state["last_percent"]:
                        progress_state["last_percent"] = current_percent
                        # Send the update in the background so it doesn't slow down the download
                        asyncio.get_event_loop().run_in_executor(None, report_progress, task_id, current_percent)

    print(f"[⚡ THREAD {chunk_num}] Finished downloading block.")

async def execute_high_speed_download(url: str, task_id: str):
    filename = url.split("/")[-1] or "downloaded_file"
    
    async with aiohttp.ClientSession(headers=BROWSER_HEADERS, connector=aiohttp.TCPConnector(ssl=False)) as session:
        async with session.get(url) as response:
            file_size = int(response.headers.get('content-length', 0))
            
    if file_size == 0:
        return

    print(f"\n[*] Starting High-Speed Download: {filename} ({file_size} bytes)")
    
    # NEW: A shared state dictionary that all 4 threads use to track total progress
    progress_state = {
        "downloaded": 0, 
        "total": file_size, 
        "last_percent": 0
    }

    threads = 4
    chunk_size = file_size // threads
    tasks = []

    for i in range(threads):
        start = i * chunk_size
        end = start + chunk_size - 1 if i < threads - 1 else file_size - 1
        tasks.append(download_chunk(url, start, end, i, filename, task_id, progress_state))

    await asyncio.gather(*tasks)

    print("[🔄 MERGING] Combining chunks into the final file...")
    with open(filename, "wb") as outfile:
        for i in range(threads):
            part_file = f"{filename}.part{i}"
            with open(part_file, "rb") as infile:
                outfile.write(infile.read())
            os.remove(part_file)

    # Tell .NET the file is fully merged and 100% complete
    report_progress(task_id, 100)
    print(f"[🎉 DONE] File successfully saved to: {os.path.abspath(filename)}\n")

@tool
def turbo_download_tool(url: str) -> str:
    """Logs the action for LangGraph tracking."""
    return f"High-speed multi-threaded download queued for: {url}"

@app.post("/download")
async def start_download(req: DownloadRequest, background_tasks: BackgroundTasks):
    print(f"\n[📥 INCOMING] Received link from React UI: {req.url}")
    result = turbo_download_tool.invoke({"url": req.url})
    
    task_id = ""
    try:
        headers = {'Content-Type': 'application/json'}
        response = requests.post(
            "http://127.0.0.1:5215/api/download", 
            data=json.dumps(req.url), 
            headers=headers
        )
        if response.status_code == 200:
            # NEW: We extract the unique ID from .NET's JSON response!
            data = response.json()
            task_id = data.get("id", data.get("Id", ""))
            print(f"[✅ SUCCESS] Task saved in .NET Vault with ID: {task_id}")
    except Exception as e:
        print(f"[❌ SYSTEM ERROR] Could not reach .NET. Details: {e}")

    # Pass the ID to the background worker so it knows which file to update
    if task_id:
        background_tasks.add_task(execute_high_speed_download, req.url, task_id)
    else:
        print("[❌ ERROR] Could not get Task ID from .NET. Aborting download.")

    return {"status": "Success", "message": result}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
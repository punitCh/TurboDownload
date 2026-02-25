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

# ---------------------------------------------------------
# 🏋️ THE MUSCLE: ASYNC MULTI-THREADING 
# ---------------------------------------------------------

# The camouflage: This tells the server we are Google Chrome on Windows
BROWSER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

async def download_chunk(url, start_byte, end_byte, chunk_num, filename):
    """Downloads a specific byte range of a file."""
    # We combine our camouflage with the specific byte range we want
    headers = {**BROWSER_HEADERS, 'Range': f'bytes={start_byte}-{end_byte}'}
    
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as session:
        async with session.get(url, headers=headers) as response:
            with open(f"{filename}.part{chunk_num}", "wb") as f:
                f.write(await response.read())
    print(f"[⚡ THREAD {chunk_num}] Finished downloading bytes {start_byte} to {end_byte}")

async def execute_high_speed_download(url: str):
    """Orchestrates the 4-thread download and merges the file."""
    filename = url.split("/")[-1] or "downloaded_file"
    
    # 1. Ask the server how big the file is (using GET instead of HEAD to bypass bot filters)
    async with aiohttp.ClientSession(headers=BROWSER_HEADERS, connector=aiohttp.TCPConnector(ssl=False)) as session:
        async with session.get(url) as response:
            file_size = int(response.headers.get('content-length', 0))
            
    if file_size == 0:
        print("[❌ ERROR] Could not get file size. Server might not allow chunking.")
        return

    print(f"\n[*] Starting High-Speed Download: {filename} ({file_size} bytes)")
    
    # 2. Divide the file into 4 chunks
    threads = 4
    chunk_size = file_size // threads
    tasks = []

    for i in range(threads):
        start = i * chunk_size
        end = start + chunk_size - 1 if i < threads - 1 else file_size - 1
        tasks.append(download_chunk(url, start, end, i, filename))

    # 3. Fire all threads at exactly the same time!
    await asyncio.gather(*tasks)

    # 4. Merge the temporary parts into the final file
    print("[🔄 MERGING] Combining chunks into the final file...")
    with open(filename, "wb") as outfile:
        for i in range(threads):
            part_file = f"{filename}.part{i}"
            with open(part_file, "rb") as infile:
                outfile.write(infile.read())
            os.remove(part_file) # Clean up the temporary files

    print(f"[🎉 DONE] File successfully saved to: {os.path.abspath(filename)}\n")
# ---------------------------------------------------------
# 🤖 THE TOOL
# ---------------------------------------------------------
@tool
def turbo_download_tool(url: str) -> str:
    """Logs the action for LangGraph tracking."""
    return f"High-speed multi-threaded download queued for: {url}"

# ---------------------------------------------------------
# 📞 THE API ENDPOINT
# ---------------------------------------------------------
@app.post("/download")
async def start_download(req: DownloadRequest, background_tasks: BackgroundTasks):
    print(f"\n[📥 INCOMING] Received link from React UI: {req.url}")
    
    # 1. Log with tool
    result = turbo_download_tool.invoke({"url": req.url})
    
    # 2. Save state to .NET Vault
    try:
        headers = {'Content-Type': 'application/json'}
        response = requests.post(
            "http://127.0.0.1:5215/api/download", 
            data=json.dumps(req.url), 
            headers=headers
        )
        if response.status_code == 200:
            print("[✅ SUCCESS] Task saved in .NET Vault!")
    except Exception as e:
        print(f"[❌ SYSTEM ERROR] Could not reach .NET. Details: {e}")

    # 3. Trigger the actual download in the background so the UI doesn't freeze
    background_tasks.add_task(execute_high_speed_download, req.url)

    return {"status": "Success", "message": result}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
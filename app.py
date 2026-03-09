from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Optional, Dict, Any, List

app = FastAPI(title="IoT Motion Dashboard with History")
templates = Jinja2Templates(directory="templates")

LATEST_DATA: Optional[Dict[str, Any]] = None
# ตัวแปรเก็บประวัติรายการทั้งหมด
HISTORY: List[Dict[str, Any]] = []

class SensorPayload(BaseModel):
    device: str
    status: str
    date: str
    time: str

@app.post("/api/data")
async def receive_data(payload: SensorPayload):
    global LATEST_DATA, HISTORY
    data = payload.dict()
    LATEST_DATA = data
    
    # เก็บข้อมูลลงในประวัติ (เพิ่มวันที่เข้าไปด้วย)
    # ใช้ insert(0, data) เพื่อให้ข้อมูลใหม่ล่าสุดอยู่บรรทัดบนสุดของตาราง
    HISTORY.insert(0, data)
    
    # จำกัดประวัติไว้ที่ 50 รายการล่าสุด
    if len(HISTORY) > 50:
        HISTORY.pop()
        
    print(f"[RECV] {payload.date} {payload.time} | {payload.status}")
    return {"ok": True}

@app.get("/api/latest")
async def get_latest():
    return LATEST_DATA if LATEST_DATA else {"device": "-", "status": "Waiting...", "date": "-", "time": "-"}

@app.get("/api/history")
async def get_history():
    return HISTORY

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("janja.html", {"request": request})
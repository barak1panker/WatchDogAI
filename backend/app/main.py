# backend/app/main.py
import asyncio
import time
import random
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from .alerts_manager import AlertsConnectionManager

app = FastAPI()
manager = AlertsConnectionManager()

# לאפשר גישה מה-frontend (http://localhost:5173 למשל)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # לשלב ראשון אפשר ככה, אחר כך מגבילים
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.websocket("/ws/alerts")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # כרגע אנחנו לא מצפים לקבל הודעות מהלקוח
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


async def camera_simulator(camera_id: str):
    """
    סימולטור מצלמה:
    כל כמה שניות מגריל "אירוע אלימות" ומדווח למנהל.
    אחר כך נחליף את זה בחיבור אמיתי למצלמה + מודל ML.
    """
    while True:
        await asyncio.sleep(3)  # כל 3 שניות
        prob = random.random()

        # נדמיין שיש "זיהוי אלימות" רק אם prob > 0.7
        if prob > 0.7:
            event = {
                "camera_id": camera_id,
                "probability": prob,
                "timestamp": time.time(),
                "type": "violence_alert",
            }
            await manager.broadcast(event)


@app.on_event("startup")
async def startup_event():
    """
    בזמן עליית השרת, מפעילים טסק אסינכרוני שרץ ברקע ומדמה מצלמה.
    בעתיד: במקום camera_simulator נשים פונקציה שמחוברת ל-RTSP + מודל.
    """
    loop = asyncio.get_event_loop()
    loop.create_task(camera_simulator("cam-01"))
    loop.create_task(camera_simulator("cam-02"))

from fastapi import FastAPI, APIRouter, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import json
import asyncio
import cv2
import base64
from services.camera_service import CameraService
from services.plate_service import PlateRecognitionService

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection with defaults
mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
db_name = os.environ.get('DB_NAME', 'plaka_db')
client = AsyncIOMotorClient(mongo_url)
db = client[db_name]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Global servisler
camera_service: Optional[CameraService] = None
plate_service: Optional[PlateRecognitionService] = None

# Define Models
class PlateRecord(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    plate_number: str
    confidence: float
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    image_data: Optional[str] = None

class PlateRecordResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str
    plate_number: str
    confidence: float
    timestamp: str
    image_data: Optional[str] = None

class CameraConfig(BaseModel):
    source: int = 0  # 0 = webcam, veya RTSP URL

# Routes
@api_router.get("/")
async def root():
    return {"message": "Plaka Tanıma Sistemi API"}

@api_router.post("/camera/start")
async def start_camera(config: CameraConfig):
    """Kamerayı başlatır"""
    global camera_service, plate_service
    
    try:
        model_path = ROOT_DIR / "modeller" / "best.pt"
        
        # Kamera servisini başlat
        if camera_service is None:
            camera_service = CameraService(camera_source=config.source)
        
        started = camera_service.start()
        if not started:
            return {
                "success": False, 
                "message": "Kamera acilamadi! Baska program kullaniyorsa kapatip tekrar deneyin."
            }
        
        # Model varsa plaka tanıma servisini başlat
        if model_path.exists():
            if plate_service is None:
                plate_service = PlateRecognitionService(str(model_path))
            return {"success": True, "message": "Kamera ve model baslatildi"}
        else:
            # Model yoksa sadece kamera çalışır (test modu)
            return {"success": True, "message": "Kamera baslatildi (TEST MODU - Model yok, plaka tanima kapali)"}
        
    except Exception as e:
        logging.error(f"Kamera başlatma hatası: {e}")
        return {"success": False, "message": f"Hata: {str(e)}"}

@api_router.post("/camera/stop")
async def stop_camera():
    """Kamerayı durdurur"""
    global camera_service
    
    if camera_service:
        camera_service.stop()
        camera_service = None
    
    return {"success": True, "message": "Kamera durduruldu"}

@api_router.get("/plates", response_model=List[PlateRecordResponse])
async def get_plates(limit: int = 50):
    """Kaydedilen plakaları getirir"""
    try:
        plates = await db.plates.find({}, {"_id": 0}).sort("timestamp", -1).limit(limit).to_list(limit)
        
        # Datetime'ı string'e çevir
        for plate in plates:
            if isinstance(plate.get('timestamp'), datetime):
                plate['timestamp'] = plate['timestamp'].isoformat()
        
        return plates
    except Exception as e:
        logging.error(f"Plaka listeleme hatası: {e}")
        return []

@api_router.delete("/plates/{plate_id}")
async def delete_plate(plate_id: str):
    """Belirli bir plaka kaydını siler"""
    try:
        result = await db.plates.delete_one({"id": plate_id})
        if result.deleted_count > 0:
            return {"success": True, "message": "Plaka kaydı silindi"}
        return {"success": False, "message": "Plaka kaydı bulunamadı"}
    except Exception as e:
        logging.error(f"Plaka silme hatası: {e}")
        return {"success": False, "message": str(e)}

@api_router.websocket("/ws/camera")
async def websocket_camera(websocket: WebSocket):
    """WebSocket ile canlı kamera akışı ve plaka tespiti"""
    await websocket.accept()
    
    try:
        while True:
            if camera_service is None:
                await websocket.send_json({
                    "type": "error",
                    "message": "Kamera servisi başlatılmamış"
                })
                await asyncio.sleep(1)
                continue
            
            # Frame al
            frame = camera_service.get_frame()
            
            if frame is None:
                await asyncio.sleep(0.1)
                continue
            
            # Frame'i base64'e çevir (plaka tespiti olmadan)
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            jpg_as_text = base64.b64encode(buffer).decode('utf-8')
            frame_data = f"data:image/jpeg;base64,{jpg_as_text}"
            
            # Plaka tespiti (sadece model varsa)
            detections = []
            plates_read = []
            
            if plate_service is not None:
                result = plate_service.process_frame(frame)
                detections = result.get('detections', [])
                plates_read = result.get('plates_read', [])
                frame_data = result.get('frame_with_boxes', frame_data)
                
                # Yeni plakalar varsa kaydet
                for plate_data in plates_read:
                    plate_record = PlateRecord(
                        plate_number=plate_data['plate_number'],
                        confidence=plate_data['confidence'],
                        image_data=frame_data
                    )
                    
                    doc = plate_record.model_dump()
                    doc['timestamp'] = doc['timestamp'].isoformat()
                    await db.plates.insert_one(doc)
            
            # WebSocket'e gönder
            await websocket.send_json({
                "type": "frame",
                "data": {
                    "image": frame_data,
                    "detections": detections,
                    "plates_read": plates_read
                }
            })
            
            await asyncio.sleep(0.05)
            
    except WebSocketDisconnect:
        logging.info("WebSocket bağlantısı kesildi")
    except Exception as e:
        logging.error(f"WebSocket hatası: {e}")
        try:
            await websocket.send_json({
                "type": "error",
                "message": str(e)
            })
        except:
            pass

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
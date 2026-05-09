import cv2
import os
import time
import json
import hashlib
from typing import List, Dict
from datetime import datetime, timedelta
from app.core.config import settings

class CCTVIntelligenceService:
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(CCTVIntelligenceService, cls).__new__(cls)
        return cls._instance

    def _get_model(self):
        if self._model is None:
            from ultralytics import YOLO
            # Initialize lightweight nano model
            self._model = YOLO('yolov8n.pt') 
        return self._model

    def _get_cache_key(self, filepath: str) -> str:
        stat = os.stat(filepath)
        key_str = f"cctv_{filepath}_{stat.st_size}_{stat.st_mtime}"
        return hashlib.md5(key_str.encode()).hexdigest()

    def process_video(self, filepath: str, evidence_id: str, base_timestamp: datetime = None) -> dict:
        start_time = time.time()
        
        cache_key = self._get_cache_key(filepath)
        cache_path = os.path.join(settings.CACHE_DIR, f"{cache_key}.json")
        
        if os.path.exists(cache_path):
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f)

        if base_timestamp is None:
            stat = os.stat(filepath)
            base_timestamp = datetime.fromtimestamp(stat.st_ctime)

        model = self._get_model()
        cap = cv2.VideoCapture(filepath)
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps <= 0:
            fps = 30.0
            
        # Process 1 frame per second to keep it extremely lightweight
        frame_interval = max(1, int(fps)) 
        
        events = []
        frame_count = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
                
            if frame_count % frame_interval == 0:
                seconds_elapsed = frame_count / fps
                current_time = base_timestamp + timedelta(seconds=seconds_elapsed)
                
                # YOLOv8 Inference
                results = model(frame, verbose=False)
                
                detected_classes = set()
                max_conf = 0.0
                
                for r in results:
                    for box in r.boxes:
                        conf = float(box.conf[0])
                        cls_id = int(box.cls[0])
                        cls_name = model.names[cls_id]
                        
                        # Only care about people, vehicles, backpacks, etc.
                        if conf > 0.45 and cls_name in ['person', 'car', 'motorcycle', 'bus', 'truck', 'backpack', 'handbag', 'suitcase', 'knife']:
                            detected_classes.add(cls_name)
                            max_conf = max(max_conf, conf)
                
                if detected_classes:
                    objects_str = ", ".join(list(detected_classes))
                    events.append({
                        "timestamp": current_time.isoformat(),
                        "event_description": f"Detected: {objects_str}",
                        "source": "cctv_yolov8n",
                        "confidence": round(max_conf, 2),
                        "evidence_id": evidence_id
                    })
            
            frame_count += 1
            
            # Max 2 minutes of video for hackathon to avoid timeouts
            if frame_count > fps * 120:
                break

        cap.release()
        
        # Merge consecutive identical detections into spans
        merged_events = []
        if events:
            current_event = events[0].copy()
            span_start = current_event["timestamp"]
            last_time = current_event["timestamp"]
            
            for i in range(1, len(events)):
                ev = events[i]
                if ev["event_description"] == current_event["event_description"]:
                    last_time = ev["timestamp"]
                else:
                    if span_start != last_time:
                        current_event["event_description"] = f"{current_event['event_description']} (Duration: from {span_start} to {last_time})"
                    merged_events.append(current_event)
                    
                    current_event = ev.copy()
                    span_start = ev["timestamp"]
                    last_time = ev["timestamp"]
            
            if span_start != last_time:
                current_event["event_description"] = f"{current_event['event_description']} (Duration: from {span_start} to {last_time})"
            merged_events.append(current_event)

        result = {
            "status": "success",
            "duration_ms": int((time.time() - start_time) * 1000),
            "events": merged_events,
            "cache_key": cache_key
        }
        
        if not os.path.exists(settings.CACHE_DIR):
            os.makedirs(settings.CACHE_DIR)
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
            
        return result

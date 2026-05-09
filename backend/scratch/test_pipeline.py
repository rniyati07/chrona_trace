import requests
import time
import os

BASE_URL = "http://localhost:8000/api"

def test_pipeline():
    print("--- Starting Forensic Pipeline Test ---")
    
    # 1. Upload Witness Statement A
    print("\n[Step 1] Uploading Witness Statement A...")
    with open("witness_a.txt", "w") as f:
        f.write("Witness report: I saw a suspicious individual at the North Gate at 10:00 AM on May 10th. He was carrying a black duffel bag.")
    
    files = {"file": ("witness_a.txt", open("witness_a.txt", "rb"), "text/plain")}
    data = {"case_id": "demo_test"}
    res = requests.post(f"{BASE_URL}/evidence/upload", files=files, data=data)
    print(f"Upload Result: {res.status_code}")
    ev_id_a = res.json()["evidence_id"]
    
    # 2. Wait for processing
    print("\n[Step 2] Waiting for OCR & Extraction...")
    for _ in range(30):
        time.sleep(2)
        status_res = requests.get(f"{BASE_URL}/evidence/list")
        ev = next((e for e in status_res.json() if e["evidence_id"] == ev_id_a), None)
        if ev and ev["ingestion_status"] == "extraction_completed":
            print("Extraction Completed!")
            print(f"Entities: {[e['value'] for e in ev['entities']]}")
            break
        print(f"Current Status: {ev['ingestion_status'] if ev else 'Pending'}")
    
    # 3. Upload CCTV Evidence B (Conflicting)
    print("\n[Step 3] Uploading Conflicting CCTV Data...")
    # Since we don't have a real video for YOLO in this test, we'll simulate a CCTV event via timeline rebuild if we had an API for it, 
    # but let's just upload another doc that claims the same person was elsewhere.
    with open("witness_b.txt", "w") as f:
        f.write("Official Report: Subject was spotted on CCTV at the South Plaza (10 miles away) at 10:05 AM on May 10th.")
    
    files = {"file": ("witness_b.txt", open("witness_b.txt", "rb"), "text/plain")}
    res = requests.post(f"{BASE_URL}/evidence/upload", files=files, data=data)
    ev_id_b = res.json()["evidence_id"]
    
    print("\n[Step 4] Waiting for Witness B processing...")
    for _ in range(30):
        time.sleep(2)
        status_res = requests.get(f"{BASE_URL}/evidence/list")
        ev = next((e for e in status_res.json() if e["evidence_id"] == ev_id_b), None)
        if ev and ev["ingestion_status"] == "extraction_completed":
            print("Witness B Extraction Completed!")
            break
            
    # 5. Rebuild Timeline & Analyze Contradictions
    print("\n[Step 5] Rebuilding Timeline & Running Contradiction Engine...")
    requests.post(f"{BASE_URL}/timeline/rebuild")
    time.sleep(2)
    con_res = requests.post(f"{BASE_URL}/contradiction/analyze")
    print(f"Contradiction Analysis: {con_res.json()}")
    
    # 6. Verify Reasoning
    print("\n[Step 6] Verifying Scenario Intelligence...")
    scenario_res = requests.get(f"{BASE_URL}/reasoning/scenarios")
    print(f"Global Summary: {scenario_res.json().get('global_summary')}")
    print(f"Top Scenario: {scenario_res.json().get('scenarios', [{}])[0].get('title')}")
    
    # 7. Test Chatbot
    print("\n[Step 7] Testing RAG Assistant...")
    chat_res = requests.post(f"{BASE_URL}/chatbot/query", json={"query": "Where was the suspect at 10 AM?"})
    print(f"Assistant Answer: {chat_res.json().get('answer')}")
    print(f"Citations: {chat_res.json().get('citations')}")

if __name__ == "__main__":
    test_pipeline()

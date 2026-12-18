import uuid

job_id = f"job_{uuid.uuid4().hex[:8]}"
print("1. job_id:", job_id)

client_data = {"video_url": "https://example.com/talk.mp4", "target_lang": "fr", "priority": 3}

record = {"job_id": job_id, **client_data, "status": "queued"}
print("2. record:", record)
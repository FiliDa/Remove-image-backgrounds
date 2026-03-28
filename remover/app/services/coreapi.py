import json
import mimetypes
import requests
from pathlib import Path

def call_core_photo2photo(image_path: str, prompt: str, user_id: str, app_id: str, username: str | None, password: str | None, source_name: str | None = None):
    url = "https://trust.coreapis.space/qwen/api/v1/photo2photo"
    params = {"user_id": user_id, "app_id": app_id}
    data = {"body": json.dumps({"promptText": prompt})}
    p = Path(image_path)
    ext = (Path(source_name).suffix.lower() if source_name else p.suffix.lower())
    if ext in (".jpg", ".jpeg"):
        mime = "image/jpeg"
    elif ext == ".png":
        mime = "image/png"
    elif ext == ".webp":
        mime = "image/webp"
    else:
        mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    # ensure filename with extension is sent
    file_name = source_name or p.name
    if not Path(file_name).suffix:
        # append extension inferred above
        if mime == "image/jpeg":
            file_name = f"{file_name}.jpg"
        elif mime == "image/png":
            file_name = f"{file_name}.png"
        elif mime == "image/webp":
            file_name = f"{file_name}.webp"
    with open(image_path, "rb") as f:
        files = {
            "image": (file_name, f, mime),
            "body": (None, json.dumps({"promptText": prompt}), "application/json"),
        }
        auth = (username, password) if username and password else None
        resp = requests.post(url, params=params, files=files, auth=auth, timeout=120)
    resp.raise_for_status()
    return resp.json()

import os
import io
import uuid
import json
from typing import List
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from PIL import Image, UnidentifiedImageError
import firebase_admin
from firebase_admin import credentials, storage


# Load environment variables
load_dotenv()
FIREBASE_CREDENTIALS = os.getenv("FIREBASE_CREDENTIALS")
FIREBASE_STORAGE_BUCKET = os.getenv("FIREBASE_STORAGE_BUCKET")

if not FIREBASE_CREDENTIALS or not FIREBASE_STORAGE_BUCKET:
    raise RuntimeError("FIREBASE_CREDENTIALS or FIREBASE_STORAGE_BUCKET not set in .env")


# Firebase Initialization
if not firebase_admin._apps:
    cred = credentials.Certificate(FIREBASE_CREDENTIALS)
    firebase_admin.initialize_app(cred, {"storageBucket": FIREBASE_STORAGE_BUCKET})

bucket = storage.bucket()


# Load allowed vibe types
with open("vibe_images.json", "r") as f:
    allowed_vibe_types = json.load(f).keys()


# App setup
app = FastAPI(title="Vibe Images Backend")


# Constants
MAX_PHOTOS = 12
MIN_PHOTOS = 1
MAX_FILE_SIZE = 10 * 1024 * 1024  
MIN_WIDTH, MIN_HEIGHT = 800, 600
ALLOWED_FORMATS = {"jpeg", "png", "jpg", "heic", "heif"}


def validate_image(file: UploadFile, content: bytes):
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File exceeds 10MB limit.")

    try:
        img = Image.open(io.BytesIO(content))
        if img.width < MIN_WIDTH or img.height < MIN_HEIGHT:
            raise HTTPException(status_code=400, detail="Image resolution too low (min 800x600).")
        if img.format.lower() not in ALLOWED_FORMATS:
            raise HTTPException(status_code=400, detail=f"Unsupported image format: {img.format}")
    except UnidentifiedImageError:
        raise HTTPException(status_code=400, detail="Invalid image file.")


@app.post("/upload-images/")
async def upload_images(
    username: str = Form(...),
    vibe_type: str = Form(...),
    files: List[UploadFile] = File(...)
):
    if vibe_type not in allowed_vibe_types:
        raise HTTPException(status_code=400, detail=f"Invalid vibe_type. Must be one of {list(allowed_vibe_types)}")

    if not files or len(files) < MIN_PHOTOS:
        raise HTTPException(status_code=400, detail=f"Upload at least {MIN_PHOTOS} image(s).")
    if len(files) > MAX_PHOTOS:
        raise HTTPException(status_code=400, detail=f"Upload at most {MAX_PHOTOS} images.")

    uploaded_urls = []

    for file in files:
        content = await file.read()
        validate_image(file, content)

        # Upload to Firebase with unique name
        blob_name = f"VibeImages/{vibe_type}/{username}/{uuid.uuid4()}-{file.filename}"
        blob = bucket.blob(blob_name)
        blob.upload_from_file(io.BytesIO(content), content_type=file.content_type)
        blob.make_public()

        uploaded_urls.append({"filename": file.filename, "url": blob.public_url})

    return JSONResponse({"uploaded_images": uploaded_urls})


@app.get("/get-images/{vibe_type}/{username}")
def get_images(vibe_type: str, username: str):
    if vibe_type not in allowed_vibe_types:
        raise HTTPException(status_code=400, detail=f"Invalid vibe_type. Must be one of {list(allowed_vibe_types)}")

    prefix = f"VibeImages/{vibe_type}/{username}/"
    blobs = list(bucket.list_blobs(prefix=prefix))

    image_urls = []
    for blob in blobs:
        blob.make_public()
        image_urls.append({"filename": blob.name.split("/")[-1], "url": blob.public_url})

    if not image_urls:
        return JSONResponse({"message": "No images found."})
    return {"images": image_urls}


@app.delete("/delete-image/")
async def delete_image(event_type: str, username: str, filename: str):
    try:
        blob_path = f"VibeImages/{event_type}/{username}/{filename}"
        blob = bucket.blob(blob_path)

        if not blob.exists():
            raise HTTPException(status_code=404, detail="File not found in storage")

        blob.delete()
        return {"message": "File deleted successfully", "path": blob_path}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting file: {str(e)}")


@app.get("/")
def root():
    return {"message": "Vibe Upload is running"}

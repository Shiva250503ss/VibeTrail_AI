from fastapi import FastAPI, File, UploadFile, HTTPException
from typing import List, Optional
import os
import uuid
import firebase_admin
from firebase_admin import credentials, storage
from dotenv import load_dotenv

load_dotenv()

FIREBASE_CREDENTIALS = os.getenv("FIREBASE_CREDENTIALS")
FIREBASE_STORAGE_BUCKET = os.getenv("FIREBASE_STORAGE_BUCKET")

app = FastAPI()

ALLOWED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"]
MAX_IMAGES = 3
MIN_IMAGES = 1

# Initialize Firebase
if not firebase_admin._apps:
    cred = credentials.Certificate(FIREBASE_CREDENTIALS)
    firebase_admin.initialize_app(cred, {"storageBucket": FIREBASE_STORAGE_BUCKET})

bucket = storage.bucket()


@app.post("/upload-images")
async def upload_images(files: Optional[List[UploadFile]] = File(None)):
    if not files or len(files) == 0:
        raise HTTPException(
            status_code=400, detail="No files uploaded. Please upload between 1 and 3 images."
        )

    if len(files) < MIN_IMAGES or len(files) > MAX_IMAGES:
        raise HTTPException(
            status_code=400,
            detail=f"Please upload between {MIN_IMAGES} and {MAX_IMAGES} images.",
        )
        
    invalid_files = [
        file.filename for file in files if file.content_type not in ALLOWED_IMAGE_TYPES
    ]
    if invalid_files:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file types detected: {', '.join(invalid_files)}. Allowed types: .jpg, .jpeg, .png, .webp",
        )

    uploaded_files = []
    for file in files:
        try:
            # Generate unique filename
            file_extension = os.path.splitext(file.filename)[1]  # keeps original extension
            unique_filename = f"{uuid.uuid4().hex}{file_extension}"

            blob_path = f"Uploads/{unique_filename}"
            blob = bucket.blob(blob_path)

            # Upload directly from memory
            file_bytes = await file.read()
            blob.upload_from_string(file_bytes, content_type=file.content_type)

            blob.make_public()  
            uploaded_files.append(blob.public_url)

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to upload {file.filename} to Firebase: {str(e)}",
            )

    return {"message": "Upload successful", "uploaded": uploaded_files}

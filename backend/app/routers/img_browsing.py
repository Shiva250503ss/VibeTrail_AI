from  fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
from PIL import Image

router = APIRouter()

ALLOWED_FORMATS = {"JPEG", "PNG", "TIFF", "WEBP"} # requested file types for the images

@router.get("/")
async def get_images_for_venue(venue_id: str):
    # stub: load your 1–3 “provided” images for this venue_id
    return {"venue_id": venue_id, "images": ["url1", "url2", "url3"]}

@router.post("/upload")
async def upload_user_images(
    venue_id: str,
    files: List[UploadFile] = File(...)
):
    if len(files) > 3:
        raise HTTPException(400, "You can upload up to 3 images")
    saved_urls = []
    for file in files:
        try:
            img = Image.open(file.file)
            if img.format not in ALLOWED_FORMATS:
                raise ValueError
        except Exception:
            raise HTTPException(400, f"{file.filename}: unsupported format")
        # TODO: save to disk or cloud, tie to this user’s session
        url = f"/temp/{file.filename}"
        saved_urls.append(url)
    return {"venue_id": venue_id, "uploaded": saved_urls}
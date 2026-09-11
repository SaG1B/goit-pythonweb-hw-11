import cloudinary
import cloudinary.uploader
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import User
from services.auth import auth_service
from config import settings

router = APIRouter(prefix="/users", tags=["users"])

cloudinary.config(
    cloud_name=settings.cloudinary_name,
    api_key=settings.cloudinary_api_key,
    api_secret=settings.cloudinary_api_secret,
    secure=True
)

@router.patch("/avatar", response_model=dict)
async def update_avatar_user(
    file: UploadFile = File(...),
    current_user: User = Depends(auth_service.get_current_user),
    db: Session = Depends(get_db)
):
    public_id = f"contacts_app/{current_user.email}"
    
    upload_result = cloudinary.uploader.upload(
        file.file, 
        public_id=public_id, 
        overwrite=True
    )
    
    avatar_url = cloudinary.CloudinaryImage(public_id).build_url(
        width=250, height=250, crop="fill", version=upload_result.get("version")
    )
    
    current_user.avatar = avatar_url
    db.commit()
    db.refresh(current_user)
    
    return {"avatar": current_user.avatar}
# 模型训练，评估和模型文件导出接口
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
import zipfile

from fastapi import APIRouter, Depends, Query
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from sqlalchemy.orm import Session

from app.api.utils import unwrap
from app.db import get_db
from app.schemas.common import ResponseModel
from app.schemas.model_version import ModelVersionCreate, ModelVersionExportBatch
from app.services.model_version_service import ModelVersionService

router = APIRouter(prefix="/model-versions", tags=["模型训练"])


@router.get("", response_model=ResponseModel)
def list_models(
    dataset_id: int | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=200),
    db: Session = Depends(get_db),
):
    return unwrap(ModelVersionService(db).get_list(dataset_id=dataset_id, page=page, page_size=page_size))








@router.get("/{model_id}", response_model=ResponseModel)
def get_model(model_id: int, db: Session = Depends(get_db)):
    return unwrap(ModelVersionService(db).get(model_id))






@router.delete("/{model_id}", response_model=ResponseModel)
def delete_model(model_id: int, db: Session = Depends(get_db)):
    return unwrap(ModelVersionService(db).delete(model_id))

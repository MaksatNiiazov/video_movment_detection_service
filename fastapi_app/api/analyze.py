import logging
import time

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from fastapi_app.core.models import VideoAnalysis
from fastapi_app.dependencies import get_db_session
from fastapi_app.services.analyzer import analyzer
from fastapi_app.services.metrics import mark_processed

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/analyze")
async def analyze_video(
    file: UploadFile = File(...), session: AsyncSession = Depends(get_db_session)
):
    request_started = time.monotonic()
    try:
        movement_detected, processing_time = await analyzer.analyze(file)
    except Exception as exc:  # noqa: BLE001
        logger.exception("Video processing failed")
        mark_processed(status="error")

        failed_entry = VideoAnalysis(
            filename=file.filename,
            movement_detected=False,
            processing_time_seconds=time.monotonic() - request_started,
            error_message=str(exc),
        )
        session.add(failed_entry)
        await session.commit()

        raise HTTPException(status_code=500, detail="Failed to process video") from exc

    analysis = VideoAnalysis(
        filename=file.filename,
        movement_detected=movement_detected,
        processing_time_seconds=processing_time,
    )

    session.add(analysis)
    await session.commit()
    await session.refresh(analysis)

    mark_processed(status="success", processing_time=processing_time)

    total_time = time.monotonic() - request_started
    logger.info(
        "Video processed",
        extra={
            "video_filename": file.filename,
            "movement_detected": movement_detected,
            "processing_duration": total_time,
        },
    )

    return {
        "id": analysis.id,
        "filename": analysis.filename,
        "movement_detected": analysis.movement_detected,
        "processing_time_seconds": analysis.processing_time_seconds,
        "created_at": analysis.created_at,
    }

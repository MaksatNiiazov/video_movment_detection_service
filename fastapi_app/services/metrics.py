from prometheus_client import Counter, Histogram


VIDEO_PROCESSED_COUNTER = Counter(
    "video_processed_total", "Number of videos processed", labelnames=["status"]
)
VIDEO_PROCESSING_TIME = Histogram(
    "video_processing_seconds", "Time spent processing videos in seconds"
)


def mark_processed(status: str, processing_time: float | None = None) -> None:
    VIDEO_PROCESSED_COUNTER.labels(status=status).inc()
    if processing_time is not None:
        VIDEO_PROCESSING_TIME.observe(processing_time)

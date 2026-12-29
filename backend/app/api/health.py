from fastapi import APIRouter, Response

from app.database.session import database_is_up

router = APIRouter(prefix="/api")


@router.get("/health")
def health(response: Response) -> dict[str, str]:
    if database_is_up():
        return {"status": "ok", "database": "up"}
    response.status_code = 503
    return {"status": "degraded", "database": "down"}

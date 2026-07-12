from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/runs", tags=["exports"])

_NOT_YET = "Report rendering arrives in Milestone 4."


@router.get("/{run_id}/export/pdf")
async def export_pdf(run_id: str):
    raise HTTPException(501, _NOT_YET)


@router.get("/{run_id}/export/excel")
async def export_excel(run_id: str):
    raise HTTPException(501, _NOT_YET)


@router.post("/{run_id}/export/jira")
async def export_jira(run_id: str):
    raise HTTPException(501, _NOT_YET)

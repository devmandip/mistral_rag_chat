from pydantic import BaseModel
from typing import List


class IngestResponse(BaseModel):
    message: str
    files_ingested: List[str]

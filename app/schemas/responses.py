from pydantic import BaseModel
from typing import Optional, List, Union

class APIResponse(BaseModel):
    status: str
    data: Optional[Union[dict, List[dict]]]
    message: Optional[str] = None
    count: Optional[int] = None
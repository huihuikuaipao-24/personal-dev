from pydantic import BaseModel, Field


class CostCenterResponse(BaseModel):
    cost_center: str = Field(min_length=1)
    accounting_area: str = Field(min_length=1)

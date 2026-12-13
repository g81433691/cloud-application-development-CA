from pydantic import BaseModel, Field


class ScanBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    version: str | None = Field(default=None, max_length=50)


class ScanCreate(ScanBase):
    pass


class Scan(ScanBase):
    id: int
    verdict: str

    model_config = {"from_attributes": True}
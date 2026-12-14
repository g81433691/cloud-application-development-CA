from pydantic import BaseModel, Field, field_validator


class ScanBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    version: str | None = Field(default=None, max_length=50)


class ScanCreate(ScanBase):
    pass


class Scan(ScanBase):
    id: int
    verdict: str
    vulns: list[str] = []

    model_config = {"from_attributes": True}

    @field_validator("vulns", mode="before")
    @classmethod
    def split_vulns(cls, value):
        # the database stores vulns as "GHSA-xxx,GHSA-yyy" but the API should return a list
        # this splits that string back into a list before pydantic sees it
        if isinstance(value, str):
            # split on comma and drop any empty strings (like if vulns is just "")
            parts = value.split(",")
            result = []
            for part in parts:
                if part:
                    result.append(part)
            return result
        return value
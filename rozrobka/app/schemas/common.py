from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class HealthResponse(ORMModel):
    status: str


class Page[T](ORMModel):
    items: list[T]
    total: int
    page: int
    page_size: int

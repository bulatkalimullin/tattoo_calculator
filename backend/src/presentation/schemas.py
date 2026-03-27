from pydantic import BaseModel, EmailStr, Field


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    master_name: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class MaterialLineIn(BaseModel):
    material_id: int
    quantity: float = Field(gt=0)


class EstimateRequest(BaseModel):
    master_id: int
    style_id: int
    body_part_id: int | None = None
    t_est_hours: float = Field(ge=0)
    materials: list[MaterialLineIn]
    session_rent: float = Field(default=0, ge=0)


class EstimateResponse(BaseModel):
    total_price: float
    breakdown: dict


class AnalyticsPoint(BaseModel):
    t: str
    price: float


class AnalyticsResponse(BaseModel):
    material_id: int
    points: list[AnalyticsPoint]

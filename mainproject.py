
from decimal import Decimal
from datetime import datetime
import enum

from fastapi import FastAPI
from pydantic import (
    BaseModel,
    Field,
    EmailStr,
    model_validator,
    ConfigDict,
    field_validator
)

app = FastAPI()


@app.get("/health")
def health():
    return {
        "message": "APP is working"
    }


class userrole(str, enum.Enum):
    tenant = "tenant"
    owner = "owner"
    admin = "admin"


class BookingStatus(str, enum.Enum):
    requested = "requested"
    approved = "approved"
    rejected = "rejected"
    cancelled = "cancelled"


class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    Role: userrole = userrole.tenant

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str):
        value = value.replace(" ", "")

        if value == "":
            raise ValueError("Name cannot be empty or only spaces")

        if not value.isalpha():
            raise ValueError("Name must contain only alphabetic characters")

        return value


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class userOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    role: userrole
    is_active: bool


class BookingCreate(BaseModel):
    property_id: int
    start_date: datetime
    end_date: datetime

    @model_validator(mode="after")
    def validate_dates(self):
        if self.start_date >= self.end_date:
            raise ValueError("Start date must be before end date")
        return self


class PropertyUpadate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=180)
    description: str | None = Field(default=None, min_length=1, max_length=10000)
    location: str | None = Field(default=None, min_length=2, max_length=225)
    price_per_month: Decimal | None = Field(
        default=None, gt=0, max_digits=10, decimal_places=2
    )
    bedroom: int | None = Field(default=None, ge=0, le=100)
    is_available: bool | None = Field(default=None)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: userOut


class PropertyCreate(BaseModel):
    title: str = Field(min_length=2, max_length=180)
    description: str = Field(min_length=1, max_length=10000)
    location: str = Field(min_length=2, max_length=255)
    price_per_month: Decimal = Field(
        gt=0, max_digits=10, decimal_places=2
    )
    bedrooms: int = Field(ge=0, le=100)


class PropertyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    title: str
    description: str
    location: str
    price_per_month: Decimal
    bedrooms: int
    image_path: str | None = None
    is_available: bool


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tenant_id: int
    property_id: int
    start_date: datetime
    end_date: datetime
    status: BookingStatus
    requested_at: datetime

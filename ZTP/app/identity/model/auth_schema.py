from pydantic import BaseModel, Field

class RegisterRequest(BaseModel):
    email: str = Field(...)
    password: str = Field(...)
    password_confirmation: str = Field(...)
    first_name: str = Field(...)
    last_name: str = Field(...)

class LoginRequest(BaseModel):
    email: str = Field(...)
    password: str = Field(...)

class UserResponse(BaseModel):
    id: int
    email: str
    first_name: str
    last_name: str
    is_active: bool

    model_config = {
        "from_attributes": True
    }

class LoginResponse(BaseModel):
    user: UserResponse
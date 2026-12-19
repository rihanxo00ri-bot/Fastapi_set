from pydantic import BaseModel, field_validator

class User(BaseModel):
    username:str
    password:str

    @field_validator("username")
    @classmethod
    def validate_username(cls, value):
        if len(value) <4:
            raise ValueError("Username must have at least 4 characters")
        return value
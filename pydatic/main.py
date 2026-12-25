from fastapi import FastAPI

from pydantic import BaseModel, field_validator, model_validator, ConfigDict


app = FastAPI()


class User(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )
    username:str
    password:str
    confirm_password: str 

    
# field validation
    @field_validator("username")
    @classmethod
    def validate_username(cls, value):
        if len(value) <4:
            raise ValueError("Username must have at least 4 characters")
        return value

    # model validator
    @model_validator(mode="after")
    def validate_pasword(self):
        if self.password != self.confirm_password:
            raise ValueError("Password did not match")
        return self


@app.post("/")
def login(user: User):
    print(user)
    print(user.model_dump())

    return f"welcome {user.username}"
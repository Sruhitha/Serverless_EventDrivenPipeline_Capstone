from typing import Optional, Union

from models.common import CommonModel


class User(CommonModel):
    email: str
    username: Optional[str] = None
    full_name: Optional[str] = None
    disabled: Optional[bool] = None


class UserInDB(User):
    hashed_password: str

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr

from fast_zero.enums import TodoState


class Message(BaseModel):
    message: str


# Dados recebidos no cadastro
class UserSchema(BaseModel):
    username: str
    email: EmailStr
    password: str


# Dados públicos do usuário: não inclui a senha
class UserPublic(BaseModel):
    id: int
    username: str
    email: EmailStr
    model_config = ConfigDict(from_attributes=True)


# Representação do usuário armazenado


# Resposta com vários usuários
class UserList(BaseModel):
    users: list[UserPublic]


class Token(BaseModel):
    access_token: str
    token_type: str


class TodoSchema(BaseModel):
    title: str
    description: str
    state: TodoState


class TodoPublic(TodoSchema):
    id: int
    created_at: datetime
    updated_at: datetime


class TodoList(BaseModel):
    todos: list[TodoPublic]


class TodoUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    state: TodoState | None = None


class FilterPage(BaseModel):
    offset: int = 0
    limit: int = 100


class FilterTodo(FilterPage):
    title: str | None = None
    description: str | None = None
    state: TodoState | None = None

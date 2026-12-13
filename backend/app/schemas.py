from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)

class ActionApproval(BaseModel):
    action_id: str
    approved: bool

class ComputerTaskRequest(BaseModel):
    goal: str = Field(min_length=1, max_length=2000)

class ComputerApproval(BaseModel):
    approval_id: str
    approved: bool

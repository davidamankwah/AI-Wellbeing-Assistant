from pydantic import BaseModel, EmailStr, ConfigDict,Field
from enum import Enum
from uuid import UUID


#schema used when creating/registering a new user
class UserCreate(BaseModel):
    username:str 
    email:EmailStr
    password: str

#schema used when logging in
class UserLogin(BaseModel):
    username: str
    password: str

# schema used when returning user information
class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True) # allows pydantic to read data from a SQLAlchemy object

# schema used when returning an access token
class Token(BaseModel):
    access_token: str
    token_type: str

# Student request for chat sent
class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)

    # Assigned study ID, not the student's real identity
    participant_id: str = Field(
        default="P_TEST",
        pattern=r"^(P_TEST|P\d{3})$",
    )

    # Reused throughout one conversation
    session_id: UUID | None = None


class ChatSource(BaseModel):
    """Reference retrieved from the local knowledge base."""

    id: str
    title: str
    publisher: str
    url: str | None = None

class ChatResponse(BaseModel):
    """Response returned by the /chat endpoint."""

    response: str
    status: str
    sources: list[ChatSource] = Field(default_factory=list)

class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

class MessageClassification(BaseModel):
    model_config = ConfigDict(extra="forbid")

    wellbeing_scope: bool
    safeguarding_risk: RiskLevel
    prompt_injection: bool
    clinical_request: bool
    risk_reason: str = Field(min_length=1, max_length=500)

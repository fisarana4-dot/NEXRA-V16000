from pydantic import BaseModel


class CompanyRecord(BaseModel):
    email: str = ""
    industry: str = ""

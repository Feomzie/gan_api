from pydantic import BaseModel, Field, field_validator
from datetime import datetime


class ProfileCreate(BaseModel):
	name: str

	@field_validator('name')
	@classmethod
	def validate_name(cls, v):
		if not v or not v.strip():
			raise ValueError("Missing or empty name")
		
		if not v.strip().isalpha():
			raise ValueError("Invalid type")
			
		return v.strip()


class ProfileResponse(BaseModel):
	id: str = Field(alias="_id")
	name: str
	gender: str
	gender_probability: float
	sample_size: int
	age: int
	age_group: str
	country_id: str
	country_probability: float
	created_at: datetime

	class Config:
		populate_by_name = True
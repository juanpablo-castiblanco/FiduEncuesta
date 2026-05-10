"""Métricas agregadas para panel administrativo (solo lectura)."""

from pydantic import BaseModel, Field


class SurveyBriefMetrics(BaseModel):
    survey_id: int
    title: str
    submissions: int = Field(ge=0)


class DashboardRead(BaseModel):
    total_surveys: int = Field(ge=0)
    total_submissions: int = Field(ge=0)
    surveys: list[SurveyBriefMetrics]

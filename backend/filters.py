"""Filtros cumulativos com colunas fixas e parâmetros vinculados."""

from calendar import monthrange
from datetime import date

from fastapi import HTTPException
from pydantic import BaseModel, Field


class Filters(BaseModel):
    model_config = {"extra": "forbid"}
    start: date = date.min
    end: date = date.max
    demand: str = Field(default="", max_length=80)
    outcome: list[str] = Field(default_factory=list, max_length=8)
    urgent: bool | None = None
    granted: bool | None = None
    min_age: int = Field(default=0, ge=0, le=119)
    max_age: int = Field(default=119, ge=0, le=119)
    component: str = Field(default="", max_length=50)
    court: str = Field(default="", max_length=50)

    def full_months(self):
        return (
            self.start.day == 1
            and self.end.day == monthrange(self.end.year, self.end.month)[1]
        )

    def without_period(self):
        return self.model_copy(update={"start": date.min, "end": date.max})

    def sql(self):
        if self.start > self.end or self.min_age > self.max_age:
            raise HTTPException(422)
        clauses = ["filed between :start and :end", "age between :min_age and :max_age"]
        if self.demand:
            clauses.append("demand=:demand")
        if self.outcome:
            clauses.append("outcome=any(:outcome)")
        if self.urgent is not None:
            clauses.append("urgent=:urgent")
        if self.granted is not None:
            clauses.append("granted=:granted")
        if self.component:
            clauses.append("t.component=:component")
        if self.court:
            clauses.append("t.jurisdiction=:court")
        return " and " + " and ".join(clauses), self.model_dump()

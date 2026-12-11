
from enum import Enum

from pydantic import BaseModel, ConfigDict, model_validator


class CalculationType(str, Enum):
    Add = "Add"
    Sub = "Sub"
    Multiply = "Multiply"
    Divide = "Divide"


class CalculationCreate(BaseModel):
    a: float
    b: float
    type: CalculationType

    @model_validator(mode="after")
    def validate_division(self):
        if self.type == CalculationType.Divide and self.b == 0:
            raise ValueError("Cannot divide by zero.")
        return self


class CalculationRead(BaseModel):
    id: int
    a: float
    b: float
    type: CalculationType
    result: float

    model_config = ConfigDict(from_attributes=True)


class CalculationStatistics(BaseModel):
    """Response schema for calculation history statistics."""

    total_calculations: int
    average_a: float | None
    average_b: float | None
    average_result: float | None
    most_used_operation: CalculationType | None
    operation_breakdown: dict[str, int]

class CalculationStatistics(BaseModel):
    """Response schema for calculation history statistics."""

    total_calculations: int
    average_a: float | None
    average_b: float | None
    average_result: float | None
    most_used_operation: CalculationType | None
    operation_breakdown: dict[str, int]

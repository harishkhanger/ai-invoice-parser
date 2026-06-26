"""Pydantic models describing the structured invoice we extract."""
from typing import List, Optional
from pydantic import BaseModel, Field


class LineItem(BaseModel):
    description: Optional[str] = None
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    amount: Optional[float] = None


class Invoice(BaseModel):
    vendor: Optional[str] = Field(None, description="Name of the company that issued the invoice")
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = Field(None, description="ISO date YYYY-MM-DD if determinable")
    currency: Optional[str] = None
    line_items: List[LineItem] = Field(default_factory=list)
    subtotal: Optional[float] = None
    tax: Optional[float] = None
    total: Optional[float] = None


class ParseResponse(BaseModel):
    invoice: Invoice
    extraction_method: str = Field(description="'text' (digital PDF) or 'ocr' (scanned)")
    model: str
    char_count: int

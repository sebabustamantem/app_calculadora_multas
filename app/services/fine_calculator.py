from datetime import datetime
from typing import List, Dict, Any
from app.services.sii_scraper import SIIScraperService

class FineCalculatorService:
    """Motor de cálculo financiero ajustado a Pesos Chilenos (CLP)."""

    def __init__(self, initial_amount: float, monthly_interest_pct: float, start_date: datetime):
        self.initial_amount = initial_amount
        self.monthly_interest_rate = monthly_interest_pct / 100.0
        self.start_date = start_date

    def compute(self) -> Dict[str, Any]:
        """Procesa el cálculo mensual desde la fecha inicial hasta el mes actual."""
        current_date = datetime.now()
        current_amount = self.initial_amount
        history: List[Dict[str, Any]] = []

        year = self.start_date.year
        month = self.start_date.month

        while (year < current_date.year) or (year == current_date.year and month <= current_date.month):
            sii_pct = SIIScraperService.get_monthly_factor(year, month)
            sii_rate = sii_pct / 100.0

            previous_amount = current_amount
            interest_amount = previous_amount * self.monthly_interest_rate
            sii_amount = previous_amount * sii_rate

            # Aplicación combinada de Interés y Reajuste SII
            current_amount = previous_amount * (1 + self.monthly_interest_rate) * (1 + sii_rate)

            history.append({
                "period": f"{month:02d}/{year}",
                "previous_amount": round(previous_amount),
                "interest_pct": round(self.monthly_interest_rate * 100, 2),
                "interest_amount": round(interest_amount),
                "sii_pct": round(sii_pct, 2),
                "sii_amount": round(sii_amount),
                "final_amount": round(current_amount)
            })

            if month == 12:
                month = 1
                year += 1
            else:
                month += 1

        return {
            "initial_amount": round(self.initial_amount),
            "final_amount": round(current_amount),
            "total_accumulated": round(current_amount - self.initial_amount),
            "total_months": len(history),
            "history": history
        }
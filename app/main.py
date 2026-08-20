from datetime import datetime
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.services.fine_calculator import FineCalculatorService

app = FastAPI(title="Calculadora de Multas e Intereses CLP")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

def format_clp(value: float) -> str:
    """Formatea un número de punto flotante a Pesos Chilenos (CLP)."""
    if value is None:
        return "$0"
    return f"${int(round(value)):,}".replace(",", ".")

templates.env.filters["clp"] = format_clp

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"result": None}
    )

@app.post("/calculate", response_class=HTMLResponse)
async def calculate(
    request: Request,
    initial_amount: str = Form(...),
    monthly_interest: float = Form(...),
    start_date: str = Form(...)
):
    try:
        parsed_date = datetime.strptime(start_date, "%Y-%m")
        now = datetime.now()
        
        # Validación Back-End: Verificar que la fecha no sea futura
        if (parsed_date.year > now.year) or (parsed_date.year == now.year and parsed_date.month > now.month):
            raise ValueError("La fecha inicial no puede ser posterior al mes y año actual.")

        clean_amount = float(initial_amount.replace(".", "").replace(",", "."))
        
        calculator = FineCalculatorService(
            initial_amount=clean_amount,
            monthly_interest_pct=monthly_interest,
            start_date=parsed_date
        )
        result = calculator.compute()
        error = None

    except ValueError as ve:
        result = None
        error = str(ve)
    except Exception as e:
        result = None
        error = f"Error en el procesamiento: {str(e)}"

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "result": result,
            "error": error,
            "initial_amount": initial_amount,
            "monthly_interest": monthly_interest,
            "start_date": start_date
        }
    )
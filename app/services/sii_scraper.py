import httpx
from bs4 import BeautifulSoup
from functools import lru_cache
from typing import Dict

class SIIScraperService:
    """Servicio para extraer la tabla de Corrección Monetaria desde el SII Chile."""

    BASE_URL = "https://www.sii.cl/valores_y_fechas/correccion_monetaria/correccion{year}.htm"

    # Mapeo de columnas HTML del SII (12 columnas correspondientes a Ene-Dic)
    MONTH_MAP = {
        1: "ene", 2: "feb", 3: "mar", 4: "abr",
        5: "may", 6: "jun", 7: "jul", 8: "ago",
        9: "sep", 10: "oct", 11: "nov", 12: "dic"
    }

    @classmethod
    @lru_cache(maxsize=32)
    def fetch_annual_data(cls, year: int) -> Dict[str, float]:
        """
        Obtiene la tabla de un año. 
        Mapea el porcentaje de reajuste aplicable para cada mes del año.
        """
        url = cls.BASE_URL.format(year=year)
        monthly_rates: Dict[str, float] = {m: 0.0 for m in cls.MONTH_MAP.values()}

        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            response = httpx.get(url, timeout=6.0, headers=headers, follow_redirects=True)
            if response.status_code != 200:
                return monthly_rates

            soup = BeautifulSoup(response.text, "html.parser")
            table = soup.find("table")
            if not table:
                return monthly_rates

            rows = table.find_all("tr")
            
            # Buscar la fila correspondiente al mes de cálculo acumulado
            for row in rows:
                cols = [c.get_text(strip=True) for c in row.find_all(["td", "th"])]
                
                # Filtrar filas de datos numéricos válidos
                if len(cols) >= 13:
                    # Extraer los porcentajes de las 12 columnas de meses
                    for idx in range(1, 13):
                        val_raw = cols[idx].replace(",", ".").replace("%", "").strip()
                        month_key = cls.MONTH_MAP[idx]
                        try:
                            val_float = float(val_raw)
                            # Si hay un valor válido registrado, actualizar
                            if val_float != 0.0:
                                monthly_rates[month_key] = val_float
                        except ValueError:
                            continue

        except Exception:
            # Ante fallo de red o cambio de estructura, retorna 0.0 para no detener la app
            pass

        return monthly_rates

    @classmethod
    def get_monthly_factor(cls, year: int, month: int) -> float:
        """Obtiene el porcentaje de reajuste para un año y mes específicos."""
        data = cls.fetch_annual_data(year)
        month_key = cls.MONTH_MAP.get(month, "")
        return data.get(month_key, 0.0)
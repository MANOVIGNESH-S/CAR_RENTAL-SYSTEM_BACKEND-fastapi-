from typing import Optional, Type, Union
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field
from datetime import datetime
from app.services.vehicle_service import VehicleService
from app.schemas.vehicles import VehicleFilters
from app.core.database import SessionLocal


class SearchVehicleInput(BaseModel):
    location: Optional[str] = Field(None, description="Location/City to search for vehicles.")
    brand: Optional[str] = Field(None, description="Car brand (e.g., Toyota, BMW).")
    category: Optional[str] = Field(None, description="Category (SUV, Sedan, Hatchback, etc).")
    min_price: Optional[Union[float, str, int]] = Field(None, description="Minimum price budget.")
    max_price: Optional[Union[float, str, int]] = Field(None, description="Maximum price budget.")
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM-DD).")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM-DD).")


class VehicleSearchTool(BaseTool):
    name: str = "search_vehicles"
    description: str = (
        "Useful for searching available cars based on location, price, dates, or brand. "
        "Returns a list of available vehicles with their details."
    )
    args_schema: Type[BaseModel] = SearchVehicleInput

    def _run(self, location: str = None, brand: str = None, category: str = None,
             min_price: Union[float, str, int] = None, 
             max_price: Union[float, str, int] = None,
             start_date: str = None, end_date: str = None):
        
        db = SessionLocal()

        try:
            service = VehicleService(db)
           
            if min_price: min_price = float(min_price)
            if max_price: max_price = float(max_price)
            
            s_date = datetime.strptime(start_date, "%Y-%m-%d").date() if start_date else None
            e_date = datetime.strptime(end_date, "%Y-%m-%d").date() if end_date else None
            
            filters = VehicleFilters(
                location=location,
                brand=[brand] if brand else None,
                category=[category] if category else None,
                min_price=min_price,
                max_price=max_price,
                start_date=s_date,
                end_date=e_date,
                available_only=True
            )
            
            results = service.list_vehicles_with_filters(
                filters=filters, page=1, page_size=5 
            )
            
            if results['total'] == 0:
                return "No vehicles found matching those criteria."

            response_lines = []
            for v in results['vehicles']:
                brand_name = v.get('brand', 'Unknown')
                model_name = v.get('model', 'Car')
                dprice = v.get('pricePerDay', 'N/A')
                hprice = v.get('pricePerHour', 'N/A')
                loc = v.get('location', 'Unknown')
                
                response_lines.append(
                    f"> ID {v.get('id')}: {brand_name} {model_name} - "
                    f"RS.{dprice}/day, RS.{hprice}/hour - Loc: {loc}"
                )
            return "\n".join(response_lines)
            
        except ValueError:
            return "Error: Price must be a valid number."
        except Exception as e:
            return f"Error executing vehicle search: {str(e)}"
        finally:
            db.close()
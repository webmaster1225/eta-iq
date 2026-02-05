"""
Maps classified financial data to ETA IQ's internal JSON schema
"""
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
import re

class ETAIQMapper:
    def __init__(self):
        # ETA IQ schema template
        self.eta_iq_template = {
            "company_name": "",
            "document_source": "",
            "processing_date": "",
            "historicals": {
                "years": [],
                "gross_revenue": [],
                "cost_of_goods_sold": [],
                "operating_expenses": [],
                "other_income": [],
                "sellers_interest_expenses": [],
                "sellers_depreciation_amortization": [],
                "sellers_income_taxes": [],
                "calculated_fields": {
                    "gross_profit": [],
                    "ebitda": [],
                    "ebit": [],
                    "net_income": []
                }
            },
            "metadata": {
                "extraction_confidence": 0.0,
                "data_quality_score": 0.0,
                "missing_fields": [],
                "assumptions": []
            }
        }
    
    def map_to_eta_iq_schema(self, classified_data: Dict[str, Any], 
                           document_metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Map classified financial data to ETA IQ's internal schema
        """
        # Initialize result with template
        result = json.loads(json.dumps(self.eta_iq_template))
        
        # Set metadata
        if document_metadata:
            result["company_name"] = document_metadata.get("company_name", "")
            result["document_source"] = document_metadata.get("file_name", "")
        
        result["processing_date"] = datetime.now().isoformat()
        
        # Extract years from the data
        years = self._extract_years(classified_data)
        result["historicals"]["years"] = years
        
        # Map each financial category
        result["historicals"]["gross_revenue"] = self._map_category_values(
            classified_data.get("gross_revenue", []), years
        )
        
        result["historicals"]["cost_of_goods_sold"] = self._map_category_values(
            classified_data.get("cost_of_goods_sold", []), years
        )
        
        result["historicals"]["operating_expenses"] = self._map_category_values(
            classified_data.get("operating_expenses", []), years
        )
        
        result["historicals"]["other_income"] = self._map_category_values(
            classified_data.get("other_income", []), years
        )
        
        result["historicals"]["sellers_interest_expenses"] = self._map_category_values(
            classified_data.get("interest_expenses", []), years
        )
        
        result["historicals"]["sellers_depreciation_amortization"] = self._map_category_values(
            classified_data.get("depreciation_amortization", []), years
        )
        
        result["historicals"]["sellers_income_taxes"] = self._map_category_values(
            classified_data.get("income_taxes", []), years
        )
        
        # Calculate derived fields
        self._calculate_derived_fields(result["historicals"])
        
        # Generate metadata
        result["metadata"] = self._generate_metadata(classified_data, result["historicals"])
        
        return result
    
    def _extract_years(self, classified_data: Dict[str, Any]) -> List[str]:
        """
        Extract year information from headers or data
        """
        years = []
        
        # Look for years in table headers
        for category_items in classified_data.values():
            if not isinstance(category_items, list):
                continue
                
            for item in category_items:
                if "table_headers" in item:
                    headers = item["table_headers"]
                    for header in headers:
                        if isinstance(header, str):
                            # Look for 4-digit years
                            year_matches = re.findall(r'\b(20\d{2}|19\d{2})\b', header)
                            years.extend(year_matches)
        
        # Remove duplicates and sort
        years = sorted(list(set(years)))
        
        # If no years found, create default years
        if not years:
            current_year = datetime.now().year
            years = [str(current_year - 2), str(current_year - 1), str(current_year)]
        
        return years
    
    def _map_category_values(self, category_items: List[Dict[str, Any]], 
                           years: List[str]) -> List[float]:
        """
        Map category items to values for each year
        """
        if not category_items:
            return [0.0] * len(years)
        
        # Initialize values array
        values = [0.0] * len(years)
        
        # Aggregate values from all items in this category
        for item in category_items:
            item_values = item.get("values", [])
            
            # Map numeric values to years
            for i, year in enumerate(years):
                if i < len(item_values):
                    value_data = item_values[i]
                    if isinstance(value_data, dict) and "parsed_value" in value_data:
                        values[i] += value_data["parsed_value"]
                    elif isinstance(value_data, (int, float)):
                        values[i] += value_data
        
        return values
    
    def _calculate_derived_fields(self, historicals: Dict[str, Any]):
        """
        Calculate derived financial fields
        """
        years_count = len(historicals["years"])
        
        # Initialize calculated fields
        historicals["calculated_fields"]["gross_profit"] = [0.0] * years_count
        historicals["calculated_fields"]["ebitda"] = [0.0] * years_count
        historicals["calculated_fields"]["ebit"] = [0.0] * years_count
        historicals["calculated_fields"]["net_income"] = [0.0] * years_count
        
        for i in range(years_count):
            # Gross Profit = Gross Revenue - COGS
            gross_profit = (
                historicals["gross_revenue"][i] - 
                historicals["cost_of_goods_sold"][i]
            )
            historicals["calculated_fields"]["gross_profit"][i] = gross_profit
            
            # EBITDA = Gross Profit - Operating Expenses + Other Income
            ebitda = (
                gross_profit - 
                historicals["operating_expenses"][i] + 
                historicals["other_income"][i]
            )
            historicals["calculated_fields"]["ebitda"][i] = ebitda
            
            # EBIT = EBITDA - Depreciation & Amortization
            ebit = (
                ebitda - 
                historicals["sellers_depreciation_amortization"][i]
            )
            historicals["calculated_fields"]["ebit"][i] = ebit
            
            # Net Income = EBIT - Interest Expenses - Income Taxes
            net_income = (
                ebit - 
                historicals["sellers_interest_expenses"][i] - 
                historicals["sellers_income_taxes"][i]
            )
            historicals["calculated_fields"]["net_income"][i] = net_income
    
    def _generate_metadata(self, classified_data: Dict[str, Any], 
                         historicals: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate metadata about the extraction and mapping process
        """
        metadata = {
            "extraction_confidence": 0.0,
            "data_quality_score": 0.0,
            "missing_fields": [],
            "assumptions": []
        }
        
        # Calculate extraction confidence
        total_items = 0
        total_confidence = 0.0
        
        for category, items in classified_data.items():
            if isinstance(items, list):
                for item in items:
                    if "confidence" in item:
                        total_confidence += item["confidence"]
                        total_items += 1
        
        if total_items > 0:
            metadata["extraction_confidence"] = total_confidence / total_items
        
        # Calculate data quality score
        required_fields = [
            "gross_revenue", "cost_of_goods_sold", "operating_expenses"
        ]
        
        filled_fields = 0
        for field in required_fields:
            if any(value != 0 for value in historicals.get(field, [])):
                filled_fields += 1
        
        metadata["data_quality_score"] = filled_fields / len(required_fields)
        
        # Identify missing fields
        for field in required_fields:
            if not any(value != 0 for value in historicals.get(field, [])):
                metadata["missing_fields"].append(field)
        
        # Add assumptions
        if len(historicals["years"]) == 3 and all(
            year.startswith("20") for year in historicals["years"]
        ):
            metadata["assumptions"].append("Years were inferred from current date")
        
        if metadata["extraction_confidence"] < 0.7:
            metadata["assumptions"].append("Low confidence extraction - manual review recommended")
        
        return metadata
    
    def validate_schema(self, eta_iq_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate the mapped data against ETA IQ schema requirements
        """
        validation_result = {
            "is_valid": True,
            "errors": [],
            "warnings": []
        }
        
        # Check required fields
        required_fields = ["company_name", "historicals"]
        for field in required_fields:
            if field not in eta_iq_data:
                validation_result["errors"].append(f"Missing required field: {field}")
                validation_result["is_valid"] = False
        
        # Check historicals structure
        if "historicals" in eta_iq_data:
            historicals = eta_iq_data["historicals"]
            
            # Check that all arrays have the same length
            years_count = len(historicals.get("years", []))
            financial_fields = [
                "gross_revenue", "cost_of_goods_sold", "operating_expenses",
                "other_income", "sellers_interest_expenses", 
                "sellers_depreciation_amortization", "sellers_income_taxes"
            ]
            
            for field in financial_fields:
                if field in historicals:
                    if len(historicals[field]) != years_count:
                        validation_result["errors"].append(
                            f"Field {field} length ({len(historicals[field])}) "
                            f"doesn't match years count ({years_count})"
                        )
                        validation_result["is_valid"] = False
        
        # Check data quality
        if "metadata" in eta_iq_data:
            metadata = eta_iq_data["metadata"]
            if metadata.get("data_quality_score", 0) < 0.5:
                validation_result["warnings"].append("Low data quality score")
            
            if metadata.get("extraction_confidence", 0) < 0.7:
                validation_result["warnings"].append("Low extraction confidence")
        
        return validation_result
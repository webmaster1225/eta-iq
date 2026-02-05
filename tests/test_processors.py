"""
Unit tests for document processors
"""
import pytest
import json
from unittest.mock import Mock, patch
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from document_processor.excel_processor import ExcelProcessor
from ml_classifier.financial_classifier import FinancialLineItemClassifier
from normalizer.eta_iq_mapper import ETAIQMapper

class TestExcelProcessor:
    def setUp(self):
        self.processor = ExcelProcessor()
    
    def test_is_numeric(self):
        processor = ExcelProcessor()
        
        # Test valid numbers
        assert processor._is_numeric("123") == True
        assert processor._is_numeric("123.45") == True
        assert processor._is_numeric("$123,456") == True
        assert processor._is_numeric("(123)") == True  # Negative in parentheses
        
        # Test invalid numbers
        assert processor._is_numeric("abc") == False
        assert processor._is_numeric("") == False
        assert processor._is_numeric("N/A") == False
    
    def test_parse_financial_number(self):
        processor = ExcelProcessor()
        
        # Test positive numbers
        assert processor._parse_financial_number("123") == 123.0
        assert processor._parse_financial_number("$123,456") == 123456.0
        
        # Test negative numbers
        assert processor._parse_financial_number("(123)") == -123.0
        
        # Test zero/empty
        assert processor._parse_financial_number("-") == 0.0
        assert processor._parse_financial_number("") == None

class TestFinancialClassifier:
    def test_classify_single_item(self):
        classifier = FinancialLineItemClassifier("test-project", "us-central1")
        
        # Test revenue classification
        assert classifier._classify_single_item("Total Revenue") == "gross_revenue"
        assert classifier._classify_single_item("Gross Sales") == "gross_revenue"
        
        # Test COGS classification
        assert classifier._classify_single_item("Cost of Goods Sold") == "cost_of_goods_sold"
        assert classifier._classify_single_item("COGS") == "cost_of_goods_sold"
        
        # Test operating expenses
        assert classifier._classify_single_item("Operating Expenses") == "operating_expenses"
        assert classifier._classify_single_item("SG&A") == "operating_expenses"
        
        # Test unclassified
        assert classifier._classify_single_item("Random Text") == "unclassified"

class TestETAIQMapper:
    def test_extract_years(self):
        mapper = ETAIQMapper()
        
        # Test data with years in headers
        test_data = {
            "gross_revenue": [{
                "table_headers": ["Line Item", "2021", "2022", "2023"],
                "description": "Revenue",
                "values": []
            }]
        }
        
        years = mapper._extract_years(test_data)
        assert years == ["2021", "2022", "2023"]
    
    def test_calculate_derived_fields(self):
        mapper = ETAIQMapper()
        
        # Test data
        historicals = {
            "years": ["2021", "2022"],
            "gross_revenue": [1000, 1200],
            "cost_of_goods_sold": [600, 720],
            "operating_expenses": [200, 240],
            "other_income": [10, 12],
            "sellers_interest_expenses": [20, 24],
            "sellers_depreciation_amortization": [50, 60],
            "sellers_income_taxes": [30, 36],
            "calculated_fields": {}
        }
        
        mapper._calculate_derived_fields(historicals)
        
        # Check gross profit calculation
        assert historicals["calculated_fields"]["gross_profit"] == [400, 480]  # 1000-600, 1200-720
        
        # Check EBITDA calculation
        assert historicals["calculated_fields"]["ebitda"] == [210, 252]  # 400-200+10, 480-240+12
        
        # Check EBIT calculation
        assert historicals["calculated_fields"]["ebit"] == [160, 192]  # 210-50, 252-60
        
        # Check Net Income calculation
        assert historicals["calculated_fields"]["net_income"] == [110, 132]  # 160-20-30, 192-24-36

class TestIntegration:
    def test_full_pipeline_mock(self):
        """Test the complete pipeline with mocked data"""
        
        # Mock extracted data
        extracted_data = {
            "tables": [{
                "headers": ["Line Item", "2021", "2022", "2023"],
                "rows": [
                    ["Total Revenue", "1000000", "1100000", "1200000"],
                    ["Cost of Goods Sold", "600000", "660000", "720000"],
                    ["Operating Expenses", "200000", "220000", "240000"]
                ]
            }]
        }
        
        # Initialize components
        classifier = FinancialLineItemClassifier("test-project", "us-central1")
        mapper = ETAIQMapper()
        
        # Classify data
        classified_data = classifier.classify_line_items(extracted_data)
        
        # Map to ETA IQ schema
        eta_iq_data = mapper.map_to_eta_iq_schema(classified_data, {
            "company_name": "Test Company",
            "file_name": "test.pdf"
        })
        
        # Validate structure
        assert "company_name" in eta_iq_data
        assert "historicals" in eta_iq_data
        assert "metadata" in eta_iq_data
        assert len(eta_iq_data["historicals"]["years"]) > 0

if __name__ == "__main__":
    pytest.main([__file__])
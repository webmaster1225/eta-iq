"""
Mock financial classifier for local development
"""
from typing import Dict, List, Any
import re

class MockFinancialLineItemClassifier:
    """Mock classifier that uses simple keyword matching"""
    
    def __init__(self, project_id: str = None, location: str = None):
        self.project_id = project_id
        self.location = location
        
        # Simple keyword mapping for classification
        self.classification_rules = {
            'gross_revenue': [
                'revenue', 'sales', 'gross sales', 'total revenue', 'net sales',
                'income', 'turnover', 'receipts'
            ],
            'cost_of_goods_sold': [
                'cost of goods sold', 'cogs', 'cost of sales', 'direct costs',
                'cost of revenue', 'cost of products sold'
            ],
            'operating_expenses': [
                'operating expenses', 'opex', 'sg&a', 'selling general administrative',
                'administrative expenses', 'selling expenses', 'general expenses',
                'operating costs', 'overhead'
            ],
            'other_income': [
                'other income', 'non-operating income', 'investment income',
                'interest income', 'dividend income', 'miscellaneous income'
            ],
            'sellers_interest_expenses': [
                'interest expense', 'interest paid', 'finance costs',
                'borrowing costs', 'debt service', 'loan interest'
            ],
            'sellers_depreciation_amortization': [
                'depreciation', 'amortization', 'depreciation and amortization',
                'd&a', 'asset depreciation', 'intangible amortization'
            ],
            'sellers_income_taxes': [
                'income tax', 'tax expense', 'provision for taxes',
                'corporate tax', 'federal tax', 'state tax'
            ]
        }
    
    def classify_line_items(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Classify financial line items using simple keyword matching
        """
        classified_data = {}
        
        # Process tables from extracted data
        if 'tables' in extracted_data:
            for table in extracted_data['tables']:
                if 'rows' in table:
                    for row in table['rows']:
                        if len(row) > 0:
                            line_item = str(row[0]).strip()
                            classification = self._classify_single_item(line_item)
                            
                            if classification != 'unclassified':
                                if classification not in classified_data:
                                    classified_data[classification] = []
                                
                                classified_data[classification].append({
                                    'description': line_item,
                                    'values': row[1:] if len(row) > 1 else [],
                                    'table_headers': table.get('headers', []),
                                    'confidence': 0.8  # Mock confidence score
                                })
        
        # Process financial tables from Excel processor
        if 'financial_tables' in extracted_data:
            for table in extracted_data['financial_tables']:
                if 'data' in table:
                    for row in table['data']:
                        if len(row) > 0:
                            line_item = str(row[0]).strip()
                            classification = self._classify_single_item(line_item)
                            
                            if classification != 'unclassified':
                                if classification not in classified_data:
                                    classified_data[classification] = []
                                
                                classified_data[classification].append({
                                    'description': line_item,
                                    'values': row[1:] if len(row) > 1 else [],
                                    'table_headers': table.get('headers', []),
                                    'confidence': 0.8  # Mock confidence score
                                })
        
        return classified_data
    
    def _classify_single_item(self, line_item: str) -> str:
        """
        Classify a single line item using keyword matching
        """
        line_item_lower = line_item.lower().strip()
        
        # Remove common prefixes/suffixes
        line_item_clean = re.sub(r'^(total|net|gross|other)\s+', '', line_item_lower)
        line_item_clean = re.sub(r'\s+(total|net|gross)$', '', line_item_clean)
        
        # Check each classification category
        for classification, keywords in self.classification_rules.items():
            for keyword in keywords:
                if keyword in line_item_lower or keyword in line_item_clean:
                    return classification
        
        return 'unclassified'
    
    def batch_classify(self, line_items: List[str]) -> List[str]:
        """
        Classify multiple line items at once
        """
        return [self._classify_single_item(item) for item in line_items]
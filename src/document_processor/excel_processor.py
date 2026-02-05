"""
Excel document processing for financial data extraction
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
import re
from io import BytesIO

class ExcelProcessor:
    def __init__(self):
        self.financial_keywords = [
            'revenue', 'sales', 'income', 'gross', 'net',
            'expenses', 'costs', 'cogs', 'operating',
            'ebitda', 'ebit', 'depreciation', 'amortization',
            'interest', 'taxes', 'profit', 'loss'
        ]
    
    def extract_financial_data(self, document_content: bytes) -> Dict[str, Any]:
        """
        Extract financial data from Excel files
        """
        try:
            # Read Excel file
            excel_file = BytesIO(document_content)
            
            # Get all sheet names
            xl_file = pd.ExcelFile(excel_file)
            sheet_names = xl_file.sheet_names
            
            extracted_data = {
                "sheets": {},
                "financial_tables": [],
                "summary": {}
            }
            
            # Process each sheet
            for sheet_name in sheet_names:
                df = pd.read_excel(excel_file, sheet_name=sheet_name, header=None)
                
                # Clean and process the sheet
                sheet_data = self._process_sheet(df, sheet_name)
                extracted_data["sheets"][sheet_name] = sheet_data
                
                # Identify financial tables
                financial_tables = self._identify_financial_tables(df, sheet_name)
                extracted_data["financial_tables"].extend(financial_tables)
            
            # Generate summary
            extracted_data["summary"] = self._generate_summary(extracted_data["financial_tables"])
            
            return extracted_data
            
        except Exception as e:
            raise Exception(f"Error processing Excel file: {str(e)}")
    
    def _process_sheet(self, df: pd.DataFrame, sheet_name: str) -> Dict[str, Any]:
        """Process individual Excel sheet"""
        # Convert DataFrame to a more manageable format
        data = []
        for idx, row in df.iterrows():
            row_data = []
            for col_idx, cell in enumerate(row):
                if pd.notna(cell):
                    row_data.append(str(cell))
                else:
                    row_data.append("")
            data.append(row_data)
        
        return {
            "name": sheet_name,
            "data": data,
            "shape": df.shape,
            "has_financial_data": self._contains_financial_keywords(df)
        }
    
    def _identify_financial_tables(self, df: pd.DataFrame, sheet_name: str) -> List[Dict[str, Any]]:
        """Identify tables that contain financial data"""
        financial_tables = []
        
        # Look for tables with financial keywords
        if not self._contains_financial_keywords(df):
            return financial_tables
        
        # Find potential header rows
        header_candidates = []
        for idx, row in df.iterrows():
            row_text = ' '.join([str(cell) for cell in row if pd.notna(cell)]).lower()
            if any(keyword in row_text for keyword in self.financial_keywords):
                header_candidates.append(idx)
        
        # Process each potential financial table
        for header_idx in header_candidates:
            table = self._extract_table_from_header(df, header_idx, sheet_name)
            if table:
                financial_tables.append(table)
        
        return financial_tables
    
    def _extract_table_from_header(self, df: pd.DataFrame, header_idx: int, sheet_name: str) -> Optional[Dict[str, Any]]:
        """Extract a financial table starting from a header row"""
        try:
            # Get header row
            header_row = df.iloc[header_idx]
            headers = [str(cell) if pd.notna(cell) else "" for cell in header_row]
            
            # Find data rows (look for numeric data in subsequent rows)
            data_rows = []
            for idx in range(header_idx + 1, min(header_idx + 50, len(df))):  # Look at next 50 rows max
                row = df.iloc[idx]
                
                # Check if row has meaningful data
                if self._is_data_row(row):
                    row_data = [str(cell) if pd.notna(cell) else "" for cell in row]
                    data_rows.append(row_data)
                elif len(data_rows) > 0:
                    # Stop if we hit an empty row after finding data
                    break
            
            if len(data_rows) > 0:
                return {
                    "sheet_name": sheet_name,
                    "header_row": header_idx,
                    "headers": headers,
                    "data": data_rows,
                    "table_type": self._classify_table_type(headers)
                }
        
        except Exception:
            pass
        
        return None
    
    def _is_data_row(self, row: pd.Series) -> bool:
        """Check if a row contains meaningful financial data"""
        non_empty_cells = [cell for cell in row if pd.notna(cell) and str(cell).strip() != ""]
        
        # Must have at least 2 non-empty cells
        if len(non_empty_cells) < 2:
            return False
        
        # Check for numeric data or financial keywords
        has_numbers = any(self._is_numeric(str(cell)) for cell in non_empty_cells)
        has_financial_terms = any(
            any(keyword in str(cell).lower() for keyword in self.financial_keywords)
            for cell in non_empty_cells
        )
        
        return has_numbers or has_financial_terms
    
    def _is_numeric(self, value: str) -> bool:
        """Check if a string represents a numeric value"""
        # Remove common formatting characters
        cleaned = re.sub(r'[,$()%]', '', value.strip())
        cleaned = cleaned.replace('(', '-').replace(')', '')  # Handle negative numbers in parentheses
        
        try:
            float(cleaned)
            return True
        except ValueError:
            return False
    
    def _parse_financial_number(self, value: str) -> Optional[float]:
        """Parse a financial number from string format"""
        if not value or value.strip() in ['-', 'N/A', '']:
            return 0.0 if value.strip() == '-' else None
        
        # Remove common formatting characters
        cleaned = value.strip()
        
        # Handle negative numbers in parentheses
        is_negative = cleaned.startswith('(') and cleaned.endswith(')')
        if is_negative:
            cleaned = cleaned[1:-1]  # Remove parentheses
        
        # Remove currency symbols, commas, and percentage signs
        cleaned = re.sub(r'[$,€£¥%]', '', cleaned)
        
        try:
            number = float(cleaned)
            return -number if is_negative else number
        except ValueError:
            return None
    
    def _contains_financial_keywords(self, df: pd.DataFrame) -> bool:
        """Check if DataFrame contains financial keywords"""
        text_content = ' '.join([
            str(cell) for row in df.values 
            for cell in row if pd.notna(cell)
        ]).lower()
        
        return any(keyword in text_content for keyword in self.financial_keywords)
    
    def _classify_table_type(self, headers: List[str]) -> str:
        """Classify the type of financial table based on headers"""
        header_text = ' '.join(headers).lower()
        
        if any(term in header_text for term in ['revenue', 'sales', 'income']):
            return 'income_statement'
        elif any(term in header_text for term in ['assets', 'liabilities', 'equity']):
            return 'balance_sheet'
        elif any(term in header_text for term in ['cash flow', 'operating', 'investing', 'financing']):
            return 'cash_flow'
        else:
            return 'financial_data'
    
    def _generate_summary(self, financial_tables: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate a summary of extracted financial data"""
        return {
            "total_tables": len(financial_tables),
            "table_types": list(set(table["table_type"] for table in financial_tables)),
            "sheets_with_data": list(set(table["sheet_name"] for table in financial_tables))
        }
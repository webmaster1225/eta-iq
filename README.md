# Financial Statement Ingestion and Normalization Pipeline

A Google Cloud Platform-based system for extracting, classifying, and normalizing financial data from various document formats into ETA IQ's internal data model.

## Overview

This pipeline processes financial documents (PDF, Excel, Google Sheets, Word, PowerPoint, XML) and maps the extracted data to ETA IQ's "Historicals" tab structure. The system is designed to handle Confidential Information Memorandums (CIMs) and other financial documents commonly used in M&A transactions.

## Architecture

### High-Level Flow
1. **Document Upload** → User uploads financial documents via web interface
2. **Document Processing** → Cloud Functions extract text and tables using Document AI
3. **Classification** → ML models classify line items into ETA IQ categories
4. **Normalization** → Data is mapped to ETA IQ's internal JSON schema
5. **Validation** → Output is validated for completeness and accuracy

### GCP Services Used
- **Cloud Functions**: Serverless document processing pipeline
- **Cloud Storage**: Secure document storage and processing queue
- **Document AI**: OCR and intelligent document parsing
- **Vertex AI**: ML-based financial line item classification
- **Cloud Run**: Scalable web interface for testing and interaction
- **Firestore**: NoSQL database for results and metadata storage

## Key Features

### Document Support
- **PDF**: CIMs, financial statements, investment teasers
- **Excel**: Financial models, management reports, data room templates
- **Word/PowerPoint**: Executive summaries, board presentations
- **Multi-format**: Handles embedded financials within broader documents

### Financial Data Extraction
- **Intelligent Table Detection**: Automatically identifies financial tables
- **Multi-year Support**: Extracts historical data across multiple years
- **Currency Handling**: Processes various number formats and currencies
- **Negative Value Detection**: Handles parentheses and other negative indicators

### ETA IQ Mapping
Maps extracted data to all required ETA IQ categories:
- Gross Revenue
- Cost of Goods Sold (COGS)
- Operating Expenses
- Other Income
- Seller's Interest Expenses
- Seller's Depreciation & Amortization
- Seller's Income Taxes

### Calculated Fields
Automatically computes derived metrics:
- Gross Profit = Gross Revenue - COGS
- EBITDA = Gross Profit - Operating Expenses + Other Income
- EBIT = EBITDA - Depreciation & Amortization
- Net Income = EBIT - Interest Expenses - Income Taxes

### Quality Assurance
- **Confidence Scoring**: ML confidence levels for each extraction
- **Data Quality Metrics**: Completeness and accuracy scoring
- **Validation Rules**: Schema and mathematical validation
- **Assumption Tracking**: Documents processing assumptions for transparency

## Project Structure

```
├── src/
│   ├── cloud_functions/        # Serverless processing functions
│   │   ├── main.py            # Main Cloud Function entry point
│   │   └── requirements.txt   # Function dependencies
│   ├── document_processor/     # Document parsing and extraction
│   │   ├── pdf_processor.py   # PDF processing with Document AI
│   │   └── excel_processor.py # Excel/spreadsheet processing
│   ├── ml_classifier/          # Financial line item classification
│   │   └── financial_classifier.py # ML-based classification engine
│   ├── normalizer/            # Data normalization and mapping
│   │   └── eta_iq_mapper.py   # ETA IQ schema mapping
│   └── web_interface/         # Testing web application
│       ├── app.py            # Flask web application
│       └── templates/        # HTML templates
├── infrastructure/            # GCP deployment scripts
│   ├── deploy.sh             # Automated deployment script
│   └── README.md             # Deployment guide
├── sample_data/              # Example inputs and outputs
│   ├── example_eta_iq_output.json # Sample output format
│   └── README.md             # Sample data documentation
├── tests/                    # Unit and integration tests
│   └── test_processors.py    # Processor unit tests
├── requirements.txt          # Python dependencies
└── .env.example             # Environment configuration template
```

## Quick Start

### 1. Prerequisites
- Google Cloud SDK installed and configured
- GCP project with billing enabled
- Required IAM permissions (Project Editor, Cloud Functions Admin, etc.)

### 2. Deploy Infrastructure
```bash
cd infrastructure
chmod +x deploy.sh
./deploy.sh YOUR_PROJECT_ID us-central1
```

### 3. Test the System
1. Access the web interface URL provided after deployment
2. Upload a sample financial document
3. View the processed results in ETA IQ format
4. Download the JSON output for integration

## Key Assumptions and Tradeoffs

### Assumptions
- Financial documents follow standard accounting formats
- Years are identifiable in table headers or nearby text
- Line items use common financial terminology
- Numeric values follow standard formatting conventions

### Tradeoffs
- **Accuracy vs Speed**: Prioritizes accuracy over processing speed
- **Flexibility vs Structure**: Handles various formats but requires structured financial data
- **Automation vs Control**: High automation with manual review capabilities
- **Cost vs Performance**: Uses premium GCP services for better accuracy

## Known Limitations and Edge Cases

### Document Format Limitations
- Scanned PDFs may have lower OCR accuracy
- Complex multi-column layouts can cause extraction issues
- Non-standard financial terminology may not classify correctly
- Very large documents (>50MB) may timeout

### Data Quality Considerations
- Confidence scores below 70% require manual review
- Missing years or incomplete data affects calculated fields
- Currency conversions are not automatically handled
- Non-USD currencies require manual specification

### Processing Constraints
- Maximum file size: 16MB via web interface
- Processing timeout: 10 minutes per document
- Concurrent processing: Limited by GCP quotas
- Storage retention: 30 days default (configurable)

## Production Considerations

### Security Enhancements
- Implement authentication and authorization
- Enable VPC networking for enhanced security
- Set up audit logging for compliance
- Configure data encryption at rest and in transit

### Scalability Improvements
- Implement batch processing for multiple documents
- Add caching for frequently processed document types
- Set up auto-scaling policies for Cloud Run
- Optimize Document AI processor selection

### Monitoring and Alerting
- Set up Cloud Monitoring dashboards
- Configure alerting for processing failures
- Implement cost monitoring and budgets
- Add performance metrics tracking

## Integration Examples

### REST API Usage
```python
import requests

# Upload document
with open('financial_document.pdf', 'rb') as f:
    response = requests.post(
        'https://your-service-url/upload',
        files={'file': f},
        data={'company_name': 'Example Corp'}
    )

result = response.json()
eta_iq_data = result['eta_iq_data']
```

### Batch Processing
```python
# Process multiple documents
documents = ['doc1.pdf', 'doc2.xlsx', 'doc3.docx']
results = []

for doc in documents:
    # Upload and process each document
    # Collect results for batch analysis
    pass
```

## Testing

### Run Unit Tests
```bash
pip install -r requirements.txt
python -m pytest tests/ -v
```

### Integration Testing
```bash
# Test with sample documents
python tests/test_integration.py
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## Support

For issues and questions:
1. Check the troubleshooting guide in `infrastructure/README.md`
2. Review the sample data and expected outputs
3. Check GCP service logs for specific errors
4. Ensure all required APIs are enabled

## License

This project is licensed under the MIT License - see the LICENSE file for details.
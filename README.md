# Fuel Price Analysis API

A FastAPI application for analyzing retail selling prices of petrol and diesel in metro cities across India. This application provides comprehensive data analysis capabilities for fuel price trends, city-wise comparisons, and product-wise analysis.

## 🚀 Features

- **Data Analysis Endpoints**: Comprehensive fuel price analysis with multiple filtering options
- **City-wise Comparisons**: Compare prices across Delhi, Mumbai, Chennai, and Kolkata
- **Product Analysis**: Separate analysis for Petrol and Diesel prices
- **Time-series Analysis**: Track price trends over time with configurable periods
- **Statistical Insights**: Average, minimum, maximum prices with standard deviation
- **RESTful API**: Well-documented API with OpenAPI/Swagger documentation
- **Docker Support**: Fully containerized application for easy deployment

## 📊 Dataset Information

- **Source**: National Data and Analytics Platform, NITI Aayog
- **Records**: 23,360 data points
- **Cities**: Delhi, Mumbai, Chennai, Kolkata
- **Products**: Petrol, Diesel
- **Time Period**: Historical data with daily price updates
- **Unit**: Indian Rupees per Liter (INR/L)

## 🛠️ Setup Instructions

### Prerequisites

- Python 3.9 or higher
- Poetry (for dependency management)
- Docker (optional, for containerized deployment)

### Local Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd fuel-price-api
   ```

2. **Install dependencies using Poetry**
   ```bash
   poetry install
   ```

3. **Activate the virtual environment**
   ```bash
   poetry shell
   ```

4. **Run the application**
   ```bash
   poetry run uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

5. **Access the API**
   - API Base URL: http://localhost:8000
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Docker Deployment

1. **Build the Docker image**
   ```bash
   docker build -t fuel-price-api .
   ```

2. **Run the container**
   ```bash
   docker run -p 8000:8000 fuel-price-api
   ```

3. **Access the API**
   - API Base URL: http://localhost:8000
   - Swagger UI: http://localhost:8000/docs

## 📚 API Endpoints

### Basic Information
- `GET /` - Root endpoint with API information
- `GET /health` - Health check endpoint
- `GET /data/info` - Dataset information and statistics
- `GET /cities` - List of all metro cities
- `GET /products` - List of all products (Petrol/Diesel)

### Analysis Endpoints

#### Average Prices
- `GET /analysis/average-prices` - Get average prices with optional filters
  - **Parameters**: `city`, `product`, `start_date`, `end_date`
  - **Response**: Statistical summary (mean, min, max, std dev, count)

#### Price Trends
- `GET /analysis/price-trends` - Analyze price trends for specific city and product
  - **Parameters**: `city` (required), `product` (required), `days` (optional, default: 30)
  - **Response**: Trend direction, percentage change, time series data

#### City Comparison
- `GET /analysis/city-comparison` - Compare prices across all cities
  - **Parameters**: `product` (required), `start_date`, `end_date`
  - **Response**: City-wise statistics and cheapest/most expensive cities

#### Product Comparison
- `GET /analysis/product-comparison` - Compare Petrol vs Diesel prices
  - **Parameters**: `city` (required), `start_date`, `end_date`
  - **Response**: Product-wise statistics and price differences

## 🧪 Testing

Run the comprehensive test suite to validate all endpoints:

```bash
# Make sure the server is running first
poetry run python main.py &

# Run tests
poetry run python test_api.py
```

## 📋 Example Usage

### Get Average Prices for Delhi
```bash
curl "http://localhost:8000/analysis/average-prices?city=Delhi"
```

### Analyze Petrol Price Trends in Mumbai
```bash
curl "http://localhost:8000/analysis/price-trends?city=Mumbai&product=Petrol&days=7"
```

### Compare Diesel Prices Across All Cities
```bash
curl "http://localhost:8000/analysis/city-comparison?product=Diesel"
```

### Compare Petrol vs Diesel in Chennai
```bash
curl "http://localhost:8000/analysis/product-comparison?city=Chennai"
```

## 🏗️ Project Structure

```
fuel-price-api/
├── main.py                 # FastAPI application
├── test_api.py            # API test suite
├── pyproject.toml         # Poetry dependencies
├── Dockerfile             # Docker configuration
├── .dockerignore          # Docker ignore file
├── README.md              # This file
└── Retail Selling Price (RSP) of Petrol and Diesel in Metro Cities.csv  # Dataset
```

## 🔧 Technology Stack

- **FastAPI**: Modern, fast web framework for building APIs
- **Pandas**: Data manipulation and analysis
- **NumPy**: Numerical computing
- **Poetry**: Dependency management
- **Docker**: Containerization
- **Uvicorn**: ASGI server

## 📈 Performance

- **Data Loading**: ~23K records loaded in-memory on startup
- **Response Time**: Sub-second response for most queries
- **Memory Usage**: Optimized for efficient data processing
- **Concurrent Requests**: Supports multiple simultaneous API calls

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is part of a technical assignment for Manufac Analytics.

## 📞 Support

For questions or issues, please refer to the API documentation at `/docs` endpoint or contact the development team.

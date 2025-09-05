from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
from datetime import datetime, date
from typing import List, Optional, Dict, Any
import os

app = FastAPI(
    title="Fuel Price Analysis API",
    description="API for analyzing retail selling prices of petrol and diesel in metro cities",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variable to store the loaded data
df = None

@app.on_event("startup")
async def load_data():
    """Load the CSV data on startup"""
    global df
    try:
        csv_path = "Retail Selling Price (RSP) of Petrol and Diesel in Metro Cities.csv"
        df = pd.read_csv(csv_path)
        
        # Clean column names
        df.columns = df.columns.str.strip()
        
        # Convert date column to datetime
        df['Calendar Day'] = pd.to_datetime(df['Calendar Day'])
        
        # Fill missing values with 0 as per assignment requirements
        df = df.fillna(0)
        
        print(f"Data loaded successfully. Shape: {df.shape}")
        print(f"Columns: {df.columns.tolist()}")
        
    except Exception as e:
        print(f"Error loading data: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to load data: {str(e)}")

@app.get("/")
async def root():
    """Root endpoint with basic information"""
    return {
        "message": "Fuel Price Analysis API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "data_info": "/data/info",
            "cities": "/cities",
            "products": "/products",
            "average_prices": "/analysis/average-prices",
            "price_trends": "/analysis/price-trends",
            "city_comparison": "/analysis/city-comparison",
            "product_comparison": "/analysis/product-comparison"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "data_loaded": df is not None}

@app.get("/data/info")
async def data_info():
    """Get basic information about the dataset"""
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    return {
        "total_records": len(df),
        "columns": df.columns.tolist(),
        "date_range": {
            "start": df['Calendar Day'].min().isoformat(),
            "end": df['Calendar Day'].max().isoformat()
        },
        "cities": df['Metro Cities'].unique().tolist(),
        "products": df['Products '].unique().tolist()
    }

@app.get("/cities")
async def get_cities():
    """Get list of all metro cities in the dataset"""
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    return {"cities": df['Metro Cities'].unique().tolist()}

@app.get("/products")
async def get_products():
    """Get list of all products in the dataset"""
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    return {"products": df['Products '].unique().tolist()}

@app.get("/analysis/average-prices")
async def get_average_prices(
    city: Optional[str] = Query(None, description="Filter by city"),
    product: Optional[str] = Query(None, description="Filter by product (Petrol/Diesel)"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)")
):
    """Get average prices with optional filters"""
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    # Create a copy of the dataframe for filtering
    filtered_df = df.copy()
    
    # Apply filters
    if city:
        filtered_df = filtered_df[filtered_df['Metro Cities'] == city]
    
    if product:
        filtered_df = filtered_df[filtered_df['Products '] == product]
    
    if start_date:
        start_dt = pd.to_datetime(start_date)
        filtered_df = filtered_df[filtered_df['Calendar Day'] >= start_dt]
    
    if end_date:
        end_dt = pd.to_datetime(end_date)
        filtered_df = filtered_df[filtered_df['Calendar Day'] <= end_dt]
    
    if len(filtered_df) == 0:
        raise HTTPException(status_code=404, detail="No data found for the given filters")
    
    # Calculate average prices
    price_col = 'Retail Selling Price (Rsp) Of Petrol And Diesel (UOM:INR/L(IndianRupeesperLitre)), Scaling Factor:1'
    
    result = filtered_df.groupby(['Metro Cities', 'Products '])[price_col].agg([
        'mean', 'min', 'max', 'std', 'count'
    ]).round(2)
    
    # Convert to dictionary for JSON response
    result_dict = {}
    for (city, product), row in result.iterrows():
        if city not in result_dict:
            result_dict[city] = {}
        result_dict[city][product] = {
            "average": float(row['mean']),
            "minimum": float(row['min']),
            "maximum": float(row['max']),
            "standard_deviation": float(row['std']) if not pd.isna(row['std']) else 0.0,
            "count": int(row['count'])
        }
    
    return {
        "filters_applied": {
            "city": city,
            "product": product,
            "start_date": start_date,
            "end_date": end_date
        },
        "average_prices": result_dict
    }

@app.get("/analysis/price-trends")
async def get_price_trends(
    city: str = Query(..., description="City name"),
    product: str = Query(..., description="Product name (Petrol/Diesel)"),
    days: int = Query(30, description="Number of recent days to analyze")
):
    """Get price trends for a specific city and product"""
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    # Filter data
    filtered_df = df[
        (df['Metro Cities'] == city) & 
        (df['Products '] == product)
    ].copy()
    
    if len(filtered_df) == 0:
        raise HTTPException(status_code=404, detail=f"No data found for {city} - {product}")
    
    # Sort by date and get recent data
    filtered_df = filtered_df.sort_values('Calendar Day')
    recent_data = filtered_df.tail(days)
    
    price_col = 'Retail Selling Price (Rsp) Of Petrol And Diesel (UOM:INR/L(IndianRupeesperLitre)), Scaling Factor:1'
    
    # Calculate trend metrics
    prices = recent_data[price_col].values
    if len(prices) < 2:
        trend_direction = "insufficient_data"
        trend_percentage = 0.0
    else:
        first_price = prices[0]
        last_price = prices[-1]
        trend_percentage = ((last_price - first_price) / first_price) * 100
        trend_direction = "increasing" if trend_percentage > 0 else "decreasing" if trend_percentage < 0 else "stable"
    
    # Prepare time series data
    time_series = []
    for _, row in recent_data.iterrows():
        time_series.append({
            "date": row['Calendar Day'].isoformat(),
            "price": float(row[price_col])
        })
    
    return {
        "city": city,
        "product": product,
        "analysis_period_days": days,
        "trend_direction": trend_direction,
        "trend_percentage": round(trend_percentage, 2),
        "current_price": float(prices[-1]) if len(prices) > 0 else None,
        "price_range": {
            "min": float(np.min(prices)),
            "max": float(np.max(prices))
        },
        "time_series": time_series
    }

@app.get("/analysis/city-comparison")
async def get_city_comparison(
    product: str = Query(..., description="Product name (Petrol/Diesel)"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)")
):
    """Compare prices across all cities for a specific product"""
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    # Filter data
    filtered_df = df[df['Products '] == product].copy()
    
    if start_date:
        start_dt = pd.to_datetime(start_date)
        filtered_df = filtered_df[filtered_df['Calendar Day'] >= start_dt]
    
    if end_date:
        end_dt = pd.to_datetime(end_date)
        filtered_df = filtered_df[filtered_df['Calendar Day'] <= end_dt]
    
    if len(filtered_df) == 0:
        raise HTTPException(status_code=404, detail=f"No data found for {product}")
    
    price_col = 'Retail Selling Price (Rsp) Of Petrol And Diesel (UOM:INR/L(IndianRupeesperLitre)), Scaling Factor:1'
    
    # Calculate statistics for each city
    city_stats = filtered_df.groupby('Metro Cities')[price_col].agg([
        'mean', 'min', 'max', 'std', 'count'
    ]).round(2)
    
    # Sort by average price
    city_stats = city_stats.sort_values('mean', ascending=False)
    
    # Convert to dictionary
    comparison_data = {}
    for city, row in city_stats.iterrows():
        comparison_data[city] = {
            "average_price": float(row['mean']),
            "minimum_price": float(row['min']),
            "maximum_price": float(row['max']),
            "standard_deviation": float(row['std']) if not pd.isna(row['std']) else 0.0,
            "data_points": int(row['count'])
        }
    
    # Find cheapest and most expensive cities
    cheapest_city = city_stats.index[-1]
    most_expensive_city = city_stats.index[0]
    
    return {
        "product": product,
        "filters_applied": {
            "start_date": start_date,
            "end_date": end_date
        },
        "city_comparison": comparison_data,
        "summary": {
            "cheapest_city": cheapest_city,
            "most_expensive_city": most_expensive_city,
            "price_difference": round(
                city_stats.loc[most_expensive_city, 'mean'] - city_stats.loc[cheapest_city, 'mean'], 2
            )
        }
    }

@app.get("/analysis/product-comparison")
async def get_product_comparison(
    city: str = Query(..., description="City name"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)")
):
    """Compare petrol and diesel prices for a specific city"""
    if df is None:
        raise HTTPException(status_code=500, detail="Data not loaded")
    
    # Filter data
    filtered_df = df[df['Metro Cities'] == city].copy()
    
    if start_date:
        start_dt = pd.to_datetime(start_date)
        filtered_df = filtered_df[filtered_df['Calendar Day'] >= start_dt]
    
    if end_date:
        end_dt = pd.to_datetime(end_date)
        filtered_df = filtered_df[filtered_df['Calendar Day'] <= end_dt]
    
    if len(filtered_df) == 0:
        raise HTTPException(status_code=404, detail=f"No data found for {city}")
    
    price_col = 'Retail Selling Price (Rsp) Of Petrol And Diesel (UOM:INR/L(IndianRupeesperLitre)), Scaling Factor:1'
    
    # Calculate statistics for each product
    product_stats = filtered_df.groupby('Products ')[price_col].agg([
        'mean', 'min', 'max', 'std', 'count'
    ]).round(2)
    
    # Convert to dictionary
    comparison_data = {}
    for product, row in product_stats.iterrows():
        comparison_data[product] = {
            "average_price": float(row['mean']),
            "minimum_price": float(row['min']),
            "maximum_price": float(row['max']),
            "standard_deviation": float(row['std']) if not pd.isna(row['std']) else 0.0,
            "data_points": int(row['count'])
        }
    
    # Calculate price difference
    if 'Petrol' in comparison_data and 'Diesel' in comparison_data:
        price_difference = comparison_data['Petrol']['average_price'] - comparison_data['Diesel']['average_price']
    else:
        price_difference = None
    
    return {
        "city": city,
        "filters_applied": {
            "start_date": start_date,
            "end_date": end_date
        },
        "product_comparison": comparison_data,
        "summary": {
            "price_difference_petrol_diesel": round(price_difference, 2) if price_difference is not None else None,
            "diesel_cheaper_by_percentage": round(
                (price_difference / comparison_data['Petrol']['average_price']) * 100, 2
            ) if price_difference is not None else None
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

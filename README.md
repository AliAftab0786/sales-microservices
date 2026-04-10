# Sales Microservice 📊 

A FastAPI-based microservice for managing sales data with comprehensive profit calculations, commission tracking, and salesperson performance analytics.

## 🚀 Features

- **Sales Management**: Create and track sales records
- **Profit Calculations**: Automatic calculation of gross profit, net profit, and profit margins
- **Commission Tracking**: Configurable commission rates for salespeople
- **Salesperson Analytics**: Performance summaries and sales statistics
- **Product Management**: Product catalog with cost and selling prices
- **Data Seeding**: Built-in sample data generation for testing
- **Health Monitoring**: Health check endpoints for monitoring
- **API Documentation**: Auto-generated OpenAPI documentation

## 🛠️ Technology Stack

- **Backend**: FastAPI (Python 3.11)
- **Database**: MongoDB with Motor (async driver)
- **Validation**: Pydantic v2
- **Containerization**: Docker & Docker Compose
- **ASGI Server**: Uvicorn
- **Database UI**: MongoDB Express (optional)

## 📁 Project Structure

```
sales-microservice/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Application configuration
│   ├── database.py          # MongoDB connection setup
│   ├── models/
│   │   └── sales.py         # Pydantic models for data validation
│   └── routers/
│       ├── sales.py         # Sales API endpoints
│       └── seeder.py        # Data seeding endpoints
├── docker-compose.yml       # Multi-service Docker setup
├── Dockerfile              # Application container definition
├── requirements.txt        # Python dependencies
├── mongo-init/             # MongoDB initialization scripts
└── README.md              # This file
```

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)

### Using Docker (Recommended)

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd sales-microservice
   ```

2. **Start the services**:
   ```bash
   docker-compose up -d
   ```

3. **Access the application**:
   - API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - MongoDB Express: http://localhost:8081 (admin/admin123)

4. **Seed sample data**:
   ```bash
   curl -X POST http://localhost:8000/seeder/products
   curl -X POST http://localhost:8000/seeder/sales
   ```

### Local Development

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set environment variables**:
   ```bash
   export MONGODB_URL="mongodb://localhost:27017"
   export DATABASE_NAME="sales_db"
   export DEFAULT_COMMISSION_RATE="0.10"
   ```

3. **Start MongoDB** (if not using Docker):
   ```bash
   mongod --dbpath /path/to/your/db
   ```

4. **Run the application**:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

## 📚 API Documentation

### Core Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Root endpoint with API information |
| `GET` | `/health` | Health check and database connectivity |
| `GET` | `/docs` | Interactive API documentation |

### Sales Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/sales/` | Create a new sale record |
| `GET` | `/sales/` | Get all sales with pagination |
| `GET` | `/sales/calculations/{sale_id}` | Get detailed calculations for a specific sale |
| `GET` | `/sales/calculations` | Get calculations for all sales |
| `GET` | `/sales/salesperson/{id}/summary` | Get sales summary for a salesperson |

### Seeder Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/seeder/products` | Seed database with sample products |
| `POST` | `/seeder/sales` | Seed database with sample sales data |

## 💡 Usage Examples

### Creating a Sale

```bash
curl -X POST "http://localhost:8000/sales/" \
-H "Content-Type: application/json" \
-d '{
  "product_id": "64f8b123456789abcdef0123",
  "quantity": 2,
  "salesperson_id": "SP001",
  "salesperson_name": "John Doe",
  "commission_rate": 0.12
}'
```

### Getting Sale Calculations

```bash
curl "http://localhost:8000/sales/calculations/64f8b123456789abcdef0123"
```

### Salesperson Performance Summary

```bash
curl "http://localhost:8000/sales/salesperson/SP001/summary"
```

## 📊 Data Models

### Sale Record
```json
{
  "id": "ObjectId",
  "product_id": "string",
  "product_name": "string",
  "quantity": "integer",
  "unit_price": "float",
  "cost_price": "float",
  "salesperson_id": "string",
  "salesperson_name": "string",
  "commission_rate": "float",
  "sale_date": "datetime"
}
```

### Sales Calculation Response
```json
{
  "sale_id": "string",
  "product_name": "string",
  "quantity": "integer",
  "unit_price": "float",
  "total_sales": "float",
  "cost_price": "float",
  "total_cost": "float",
  "gross_profit": "float",
  "commission_rate": "float",
  "commission_amount": "float",
  "net_profit": "float",
  "profit_margin": "float"
}
```

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MONGODB_URL` | `mongodb://localhost:27017` | MongoDB connection string |
| `DATABASE_NAME` | `sales_db` | Database name |
| `DEFAULT_COMMISSION_RATE` | `0.10` | Default commission rate (10%) |

### Docker Compose Services

- **app**: FastAPI application (port 8000)
- **mongodb**: MongoDB database (port 27017)
- **mongo-express**: Database management UI (port 8081)

## 🧪 Testing

### Health Check
```bash
curl http://localhost:8000/health
```

### Interactive Testing
Visit http://localhost:8000/docs for Swagger UI with interactive API testing.

## 🔄 Business Logic

### Profit Calculations

1. **Total Sales** = quantity × unit_price
2. **Total Cost** = quantity × cost_price
3. **Gross Profit** = total_sales - total_cost
4. **Commission Amount** = total_sales × commission_rate
5. **Net Profit** = gross_profit - commission_amount
6. **Profit Margin** = (gross_profit / total_sales) × 100

### Commission System

- Default commission rate: 10%
- Configurable per sale
- Calculated on total sales amount
- Deducted from gross profit to determine net profit

## 🚀 Deployment

### Production Considerations

1. **Environment Variables**: Set appropriate production values
2. **CORS**: Configure specific allowed origins instead of `"*"`
3. **Database**: Use MongoDB Atlas or managed MongoDB service
4. **Monitoring**: Implement logging and monitoring solutions
5. **Security**: Add authentication and authorization
6. **Scaling**: Consider horizontal scaling with load balancer

### Docker Production Build

```bash
# Build for production
docker build -t sales-microservice:latest .

# Run with production environment
docker run -d \
  -p 8000:8000 \
  -e MONGODB_URL="mongodb://your-mongo-host:27017" \
  -e DATABASE_NAME="sales_prod" \
  sales-microservice:latest
```

## 🛠️ Development

### Adding New Features

1. **Models**: Add new Pydantic models in `app/models/`
2. **Endpoints**: Create new routers in `app/routers/`
3. **Database**: Extend database operations in respective router files
4. **Testing**: Test endpoints using `/docs` interface

### Code Structure

- **Async/Await**: All database operations are asynchronous
- **Pydantic v2**: Modern data validation and serialization
- **FastAPI**: Auto-generated OpenAPI documentation
- **Motor**: Async MongoDB driver for better performance

## 📝 License

This project is licensed under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For questions or issues:
- Check the API documentation at `/docs`
- Review this README
- Create an issue in the repository

---

**Happy Selling! 🎯**

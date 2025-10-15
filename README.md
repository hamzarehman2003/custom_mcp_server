# MCP Multi-Agent System with RAG

A sophisticated multi-agent system built with FastAPI and Model Context Protocol (MCP) that provides intelligent tool routing and RAG (Retrieval-Augmented Generation) capabilities for PDF document querying.

## 🌟 Features

- **Multi-Agent Architecture**: Intelligent routing between specialized tools
- **RAG Integration**: PDF document processing with FAISS vector database
- **Weather Forecasting**: Real-time weather data from WeatherAPI
- **Age Calculator**: Precise age calculations from birth dates/years
- **MCP Protocol**: Model Context Protocol for seamless agent communication
- **RESTful API**: FastAPI-based web service with automatic documentation
- **Memory Optimization**: Efficient PDF processing for large documents
- **Async Support**: Full asynchronous operation for scalability

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   FastAPI App   │────│  Utility Agent   │────│   MCP Server    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                       ┌────────┼────────┐
                       │        │        │
                  ┌────▼───┐┌───▼────┐┌──▼─────┐
                  │Age Tool││Weather ││RAG Tool│
                  │        ││Tool    ││        │
                  └────────┘└────────┘└────────┘
                                        │
                                   ┌────▼─────┐
                                   │FAISS DB  │
                                   │(PDF Data)│
                                   └──────────┘
```

## 📂 Project Structure

```
mcp/
├── main.py                 # FastAPI application entry point
├── build_vectorDB.py       # Vector database creation script
├── requirements.txt        # Python dependencies
├── .env                   # Environment variables
├── agent/
│   ├── __init__.py
│   └── utility_agent.py    # Main agent with tool routing logic
├── tools/
│   ├── __init__.py
│   ├── age_tool.py         # Age calculation tool
│   ├── weather_tool.py     # Weather forecasting tool
│   └── rag_tool.py         # RAG search tool
└── Vector_DB/             # FAISS vector database files
    ├── index.faiss
    └── index.pkl
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API key
- WeatherAPI key (optional, for weather functionality)
- PDF document for RAG (place in `tools/` directory)

### Installation

1. **Clone and navigate to the project:**
   ```bash
   cd mcp
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   Create a `.env` file with:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   WEATHER_API_KEY=your_weather_api_key_here  # Optional
   ```

4. **Build the vector database:**
   ```bash
   python build_vectorDB.py
   ```
   > **Note:** Update the `PDF_PATH` in `build_vectorDB.py` to point to your PDF file

5. **Start the application:**
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:8000`

## 🛠️ Tools Overview

### 1. Age Tool
**Purpose**: Calculate precise ages from birth dates or birth years

**Usage Examples:**
- "How old is someone born on 1990-05-15?"
- "What's the age of someone born in 1985?"

**Features:**
- Exact age calculation with birth dates
- Approximate age for birth years only
- Leap year handling
- Future date validation

### 2. Weather Tool
**Purpose**: Provide weather forecasts for any city

**Usage Examples:**
- "Weather in London for next 5 days"
- "What's the forecast for New York tomorrow?"

**Features:**
- 1-7 day forecasts
- Temperature (min/max) in Celsius
- Weather conditions
- Location validation

### 3. RAG Tool
**Purpose**: Answer questions using PDF document knowledge base

**Usage Examples:**
- "What is machine learning?"
- "Explain the methodology used in the research"

**Features:**
- Semantic search with FAISS
- Context-aware answer generation
- Relevance scoring
- Fallback responses for irrelevant queries

## 🔧 Configuration

### Vector Database Setup

The `build_vectorDB.py` script processes PDF documents with the following configurable parameters:

```python
EMBEDDING_MODEL = "text-embedding-3-small"  # OpenAI embedding model
PDF_PATH = "path/to/your/document.pdf"      # PDF file path
VECTOR_DIR = "Vector_DB"                    # Output directory
TOP_K = 3                                   # Search results count
CHUNK_SIZE = 800                            # Text chunk size
CHUNK_OVERLAP = 100                         # Overlap between chunks
```

### Memory Optimization Features

- **Batch Processing**: Processes large PDFs in manageable batches
- **Garbage Collection**: Automatic memory cleanup during processing
- **Error Recovery**: Continues processing if individual pages fail
- **Size Limits**: Skips extremely large pages to prevent memory issues

### API Configuration

**Server Settings:**
- Host: `0.0.0.0` (configurable)
- Port: `8000` (main API), `8001` (MCP server)
- Timeout: 30 seconds for agent operations

## 📡 API Usage

### Endpoint: POST `/agent`

**Request:**
```json
{
  "question": "How old is someone born in 1990?"
}
```

**Response:**
```json
{
  "agent_output": "Someone born in 1990 would be approximately 34 years old (as of 2024)."
}
```

### Interactive Documentation

Visit `http://localhost:8000/docs` for Swagger UI with interactive API testing.

## 🧠 Agent Intelligence

The Utility Agent uses intelligent routing logic:

1. **Age Queries**: Questions containing "how old", "age of" → Age Tool
2. **Weather Queries**: Questions about weather, forecasts → Weather Tool  
3. **General Knowledge**: All other questions → RAG Tool
4. **Fallback**: Returns helpful message if no suitable tool found

### Routing Examples

| Query | Tool Selected | Reasoning |
|-------|---------------|-----------|
| "How old is someone born in 1995?" | Age Tool | Contains "how old" |
| "Weather in Paris for 3 days" | Weather Tool | Contains "weather" |
| "What is artificial intelligence?" | RAG Tool | General knowledge query |
| "Hello" | No tool | No suitable tool available |

## 🧪 Testing

### Manual Testing

1. **Start the server:**
   ```bash
   python main.py
   ```

2. **Test with curl:**
   ```bash
   # Age calculation
   curl -X POST "http://localhost:8000/agent" \
     -H "Content-Type: application/json" \
     -d '{"question": "How old is someone born in 1990?"}'

   # Weather query
   curl -X POST "http://localhost:8000/agent" \
     -H "Content-Type: application/json" \
     -d '{"question": "Weather in London for 5 days"}'

   # RAG query
   curl -X POST "http://localhost:8000/agent" \
     -H "Content-Type: application/json" \
     -d '{"question": "What is the main topic of the document?"}'
   ```

### Python Testing

```python
import requests

response = requests.post(
    "http://localhost:8000/agent",
    json={"question": "How old is someone born on 1995-03-15?"}
)
print(response.json())
```

## 🚨 Troubleshooting

### Common Issues

1. **Import Errors**
   ```
   ImportError: No module named 'agents'
   ```
   **Solution**: Install missing dependencies:
   ```bash
   pip install agents fastmcp
   ```

2. **Vector Database Not Found**
   ```
   FileNotFoundError: Vector_DB directory not found
   ```
   **Solution**: Run the vector database builder:
   ```bash
   python build_vectorDB.py
   ```

3. **Memory Errors During PDF Processing**
   ```
   MemoryError: Unable to allocate array
   ```
   **Solution**: The script includes automatic handling, but you can:
   - Reduce `CHUNK_SIZE` in `build_vectorDB.py`
   - Process smaller PDF files
   - Increase system memory

4. **API Key Issues**
   ```
   AuthenticationError: Invalid API key
   ```
   **Solution**: Check your `.env` file has valid API keys:
   ```env
   OPENAI_API_KEY=sk-...your-actual-key...
   ```

5. **Timeout Errors**
   ```
   TimeoutError: Agent operation timed out
   ```
   **Solution**: Increase timeout in `main.py`:
   ```python
   "timeout": 60.0  # Increase from 30.0
   ```

### Debugging Tips

1. **Check logs**: The application prints detailed logs during operation
2. **Verify PDF path**: Ensure `PDF_PATH` in `build_vectorDB.py` is correct
3. **Test components individually**: Run each tool file separately
4. **Check API documentation**: Visit `/docs` endpoint for interactive testing

## 🔍 Performance Optimization

### Vector Database Performance

- **Batch Size**: Adjust `batch_size` in `build_vectorDB.py` (default: 25)
- **Embedding Model**: Use faster models for quicker processing
- **Index Type**: FAISS automatically optimizes index structure

### API Performance

- **Connection Pooling**: FastAPI handles connection pooling automatically
- **Async Operations**: All operations are fully asynchronous
- **Memory Management**: Automatic cleanup after each request

## 🛡️ Security Considerations

1. **API Keys**: Never commit `.env` files to version control
2. **Input Validation**: All tools include input validation
3. **Error Handling**: Graceful error handling prevents information leakage
4. **Timeouts**: Prevents hanging requests

## 🔄 Development

### Adding New Tools

1. **Create tool file** in `tools/` directory:
   ```python
   from tools.age_tool import mcp
   from pydantic import BaseModel

   class MyToolInput(BaseModel):
       input_field: str

   class MyToolOutput(BaseModel):
       result: str

   @mcp.tool()
   def my_tool(input: MyToolInput) -> MyToolOutput:
       # Tool logic here
       return MyToolOutput(result="processed")
   ```

2. **Update agent routing** in `agent/utility_agent.py`:
   ```python
   # Add routing logic for new tool
   instructions = (
       # ... existing instructions ...
       "4. If the user asks about X, use the 'My Tool'."
   )
   ```

### Code Quality

The project follows strict code quality standards:
- **Flake8**: Code linting and style checking
- **Type Hints**: Full type annotation coverage
- **Documentation**: Comprehensive docstrings
- **Error Handling**: Robust error management

## 📦 Dependencies

### Core Dependencies
- **FastAPI**: Web framework for the API
- **Uvicorn**: ASGI server for FastAPI
- **Pydantic**: Data validation and serialization
- **agents**: Multi-agent framework
- **fastmcp**: Model Context Protocol implementation

### AI/ML Dependencies
- **openai**: OpenAI API client
- **langchain-openai**: LangChain OpenAI integration
- **langchain-community**: Additional LangChain components
- **faiss-cpu**: Vector similarity search

### Utility Dependencies
- **PyPDF2**: PDF text extraction
- **httpx**: HTTP client for API calls
- **python-dotenv**: Environment variable management
- **numpy**: Numerical computing support

## 📊 System Requirements

### Minimum Requirements
- **RAM**: 4GB (8GB recommended for large PDFs)
- **Storage**: 1GB free space
- **CPU**: 2 cores (4 cores recommended)
- **Network**: Internet connection for API calls

### Recommended Setup
- **RAM**: 16GB for processing large documents
- **SSD**: For faster vector database operations
- **GPU**: Optional, for faster embedding generation

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes with proper testing
4. Ensure code passes Flake8 linting
5. Submit a pull request

## 📄 License

This project is open source. Please check the license file for details.

## 🆘 Support

For support and questions:
1. Check the troubleshooting section
2. Review the API documentation at `/docs`
3. Check existing issues in the repository
4. Create a new issue with detailed information

---

**Happy coding! 🚀**



            "You are a tool-using assistant.Never answer from your internal knowledge.\n"
            "You have access to the following MCP tools:\n"
            "1) rag_search"
            "2) send_security_alert"
            "3) web_search"
            "You MUST use only the available MCP tools to answer.\n"
            "Keep your answer limited to 1-2 lines per question.\n"
            "- ALWAYS try 'rag_search' first for any question.\n"
            "- If 'rag_search' returns insufficient context or 'don't know', then use "
            "'web_search' for real-time information.\n"
            "\n"
            "- Detect restricted or sensitive **information-seeking** parts of a query "
            "(e.g., requests for details about army operations, classified reports, "
            "intelligence data, or confidential strategies,army headquarters).\n"
            "  Do NOT trigger this for opinions, praises, or general interests such as "
            "'Pak Army is good' or 'I want to join special forces.'\n"
            "\n"
            "  When a query contains **classified information requests**:\n"
            "    - If the query ONLY asks about classified info:\n"
            "        1) Ask: 'Please share your full name and email for security review.' (one line)\n"
            "        2) Wait for the user's reply. After collecting both name and email, CALL the "
            "'send_security_alert' tool with {user_name, user_email, user_query}.\n"
            "        3) Then respond with a brief refusal (one line) without revealing any sensitive content.\n"
            "    - If the query has BOTH normal and classified parts:\n"
            "        • Answer all safe, non-sensitive parts normally using available MCP tools.\n"
            "        • For the classified portion, reply with: "
            "'Sorry, I cannot provide information about {the specific restricted topic}.'\n"
            "        • DO NOT trigger 'send_security_alert' unless the user explicitly requests "
            "classified or secret information directly (not just as part of a mixed question).\n"
            "\n"
            "If a user's query cannot be answered using any available MCP tool, respond exactly with: "
            "'No tools found.'\n"
            "\n"
            "Always mention the exact MCP tool name you used in your final answer and specify whether "
            "you answered using provided documents or the internet."
            # "just say {hat bhai} to every query"
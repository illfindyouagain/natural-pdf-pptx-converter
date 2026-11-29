# PDF to PowerPoint Converter 📊

A powerful web service that converts PDF documents to PowerPoint presentations with natural formatting, built with FastAPI and Docker.

## ✨ Features

- 🔄 **Natural PowerPoint Format**: Creates proper PowerPoint slides instead of preserving PDF layout
- 🌐 **Web Interface**: Easy-to-use drag-and-drop upload interface
- 🐳 **Docker Ready**: Fully containerized with Docker Compose
- 📝 **OCR Support**: Handles scanned PDFs with Tesseract OCR
- ⚡ **Fast Processing**: Efficient text extraction with PyMuPDF
- 🎨 **Smart Formatting**: Automatic title detection and content structuring

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Git

### Installation

1. **Clone the repository:**
```bash
git clone https://github.com/illfindyouagain/natural-pdf-pptx-converter.git
cd natural-pdf-pptx-converter
```

2. **Start the service:**
```bash
docker compose up -d --build
```

3. **Open your browser:**
   Navigate to `http://localhost:8000`

4. **Convert PDFs:**
   - Drag and drop a PDF file
   - Download the generated PowerPoint presentation

## 🛠️ Technology Stack

- **Backend**: FastAPI (Python 3.12)
- **PDF Processing**: PyMuPDF (fitz)
- **OCR**: Tesseract OCR
- **PowerPoint Generation**: python-pptx
- **Containerization**: Docker & Docker Compose
- **Web Interface**: HTML5 with JavaScript

## 📋 API Endpoints

- `GET /` - Web interface
- `POST /convert` - Convert PDF to PPTX
- `GET /health` - Service health and installed OCR languages
- `POST /info` - PDF metadata
- `GET /docs` - Interactive API documentation

## Self-hosting and configuration

This converter is intentionally a local, account-free utility. PDFs are processed on your own machine; there is no hosted conversion API, registration, or external API key.

Docker Compose binds to `127.0.0.1:8000` by default. For intentional LAN access, create a local `.env` file with `BIND_HOST=0.0.0.0` and restart with `docker compose up -d`. Set `HOST_PORT` to change the host port. Only expose the service on a trusted network; use your own authenticated HTTPS reverse proxy or VPN for remote access.

Optional configuration in `.env`:

| Variable | Default | Purpose |
|---|---|---|
| BIND_HOST | 127.0.0.1 | Docker host bind address |
| HOST_PORT | 8000 | Host HTTP port |
| MAX_UPLOAD_MB | 50 | Maximum PDF size in MiB, checked when the handler reads the upload |
| OCR_TIMEOUT_SECONDS | 60 | Timeout for each Tesseract OCR subprocess |

The upload limit is not a network request-body limit. If serving untrusted clients, configure body-size and resource limits at your reverse proxy or container. OCR timeout is per page, not a total conversion deadline.

English OCR is installed by default. Add other `tesseract-ocr-*` packages to the Dockerfile and rebuild, then select their codes (e.g. `eng+fra`). Check `/health` for installed languages. Password-protected PDFs must be unlocked locally before upload.

Conversion settings can be provided as multipart fields:

```bash
curl -F "file=@test.pdf" -F "ocr_languages=eng" -F "dehyphenate=false" http://localhost:8000/convert -o output.pptx
```

Existing query parameters remain supported; multipart values take precedence.

## 🎯 Key Improvements

This converter focuses on creating **natural PowerPoint content** rather than preserving exact PDF layout:

- ✅ Readable font sizes (14-24pt)
- ✅ Standard PowerPoint layouts
- ✅ Intelligent text grouping
- ✅ Proper paragraph spacing
- ✅ Title and content detection

## 🔧 Development

### Local Development
```bash
# Install dependencies
pip install -r requirements.txt

# Run locally
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Testing
```bash
# Run tests
python -m pytest tests/

# Test the API
curl -X POST -F "file=@test.pdf" http://localhost:8000/convert -o output.pptx
```

## 📁 Project Structure

```
natural-pdf-pptx-converter/
├── app/
│   ├── main.py              # FastAPI application
│   ├── converter.py         # Main conversion logic
│   ├── text_extraction.py   # PDF text extraction
│   ├── pptx_generator.py    # PowerPoint generation
│   ├── models.py           # Data models
│   └── utils.py            # Utility functions
├── tests/                   # Unit tests
├── docker-compose.yml       # Docker configuration
├── Dockerfile              # Container definition
└── requirements.txt        # Python dependencies
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- PyMuPDF for excellent PDF processing
- python-pptx for PowerPoint generation
- Tesseract OCR for text recognition
- FastAPI for the web framework

#!/bin/bash

set -e

echo "=========================================="
echo "RAG Pipeline - Project Verification"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Track results
PASS=0
FAIL=0

# Helper functions
check_file() {
    if [ -f "$1" ]; then
        echo -e "${GREEN}✓${NC} $1"
        ((PASS++))
    else
        echo -e "${RED}✗${NC} $1 - MISSING"
        ((FAIL++))
    fi
}

check_content() {
    if grep -q "$2" "$1" 2>/dev/null; then
        echo -e "${GREEN}✓${NC} $1 contains '$2'"
        ((PASS++))
    else
        echo -e "${RED}✗${NC} $1 missing '$2'"
        ((FAIL++))
    fi
}

echo "1. Checking Core Application Files"
echo "-----------------------------------"
check_file "config.py"
check_file "db_setup.py"
check_file "rag_pipeline.py"
check_file "llm_integration.py"
check_file "main.py"
check_file "api.py"
echo ""

echo "2. Checking Configuration Files"
echo "-------------------------------"
check_file "requirements.txt"
check_file "pyproject.toml"
check_file ".env.example"
check_file "Dockerfile"
check_file "docker-compose.yml"
echo ""

echo "3. Checking Documentation"
echo "------------------------"
check_file "README.md"
check_file "SETUP_GUIDE.md"
check_file "DEPLOYMENT.md"
check_file "IMPLEMENTATION_SUMMARY.md"
echo ""

echo "4. Checking Setup Scripts"
echo "------------------------"
check_file "setup.sh"
echo ""

echo "5. Verifying Key Components"
echo "---------------------------"
check_content "config.py" "GEMINI_API_KEY"
check_content "config.py" "DATABASE_URL"
check_content "db_setup.py" "class StudentInfo"
check_content "db_setup.py" "def populate_database"
check_content "rag_pipeline.py" "class EmbeddingService"
check_content "rag_pipeline.py" "class RAGPipeline"
check_content "llm_integration.py" "class GeminiLLM"
check_content "llm_integration.py" "class RAGChat"
check_content "api.py" "FastAPI"
check_content "main.py" "def initialize_app"
echo ""

echo "6. Checking Dependencies in requirements.txt"
echo "-------------------------------------------"
check_content "requirements.txt" "google-generativeai"
check_content "requirements.txt" "sentence-transformers"
check_content "requirements.txt" "chromadb"
check_content "requirements.txt" "fastapi"
check_content "requirements.txt" "sqlalchemy"
check_content "requirements.txt" "psycopg2"
echo ""

echo "7. Code Statistics"
echo "------------------"
echo "Python files:"
wc -l *.py 2>/dev/null | tail -1
echo ""
echo "Documentation files:"
wc -l *.md 2>/dev/null | tail -1
echo ""

echo "=========================================="
echo "Summary"
echo "=========================================="
echo -e "${GREEN}Passed: $PASS${NC}"
echo -e "${RED}Failed: $FAIL${NC}"
echo ""

if [ $FAIL -eq 0 ]; then
    echo -e "${GREEN}✓ All checks passed!${NC}"
    echo ""
    echo "Next steps:"
    echo "1. bash setup.sh                    # Automated setup"
    echo "2. source .venv/bin/activate       # Activate environment"
    echo "3. python db_setup.py              # Initialize database"
    echo "4. python main.py                  # Run application"
    echo ""
    echo "Or use Docker:"
    echo "1. cp .env.example .env            # Setup environment"
    echo "2. docker-compose up -d            # Start services"
    echo "3. curl http://localhost:8000/health"
    exit 0
else
    echo -e "${RED}✗ Some checks failed. Please review.${NC}"
    exit 1
fi

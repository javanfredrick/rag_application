#!/bin/bash

set -e

echo "=========================================="
echo "RAG Pipeline Setup Script"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}✓${NC} Python version: $PYTHON_VERSION"

# Create virtual environment
VENV_PATH=".venv"
if [ ! -d "$VENV_PATH" ]; then
    echo ""
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv "$VENV_PATH"
    echo -e "${GREEN}✓${NC} Virtual environment created at $VENV_PATH"
else
    echo -e "${GREEN}✓${NC} Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo -e "${YELLOW}Activating virtual environment...${NC}"
source "$VENV_PATH/bin/activate"
echo -e "${GREEN}✓${NC} Virtual environment activated"

# Upgrade pip
echo ""
echo -e "${YELLOW}Upgrading pip...${NC}"
pip install --upgrade pip > /dev/null 2>&1
echo -e "${GREEN}✓${NC} pip upgraded"

# Install requirements
echo ""
echo -e "${YELLOW}Installing dependencies...${NC}"
pip install -r requirements.txt
echo -e "${GREEN}✓${NC} Dependencies installed"

# Setup environment file
echo ""
echo -e "${YELLOW}Setting up environment...${NC}"
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${GREEN}✓${NC} Created .env file from template"
    echo -e "${YELLOW}⚠ Please edit .env with your configuration:${NC}"
    echo "  - GEMINI_API_KEY"
    echo "  - Database credentials (if using external database)"
else
    echo -e "${GREEN}✓${NC} .env file already exists"
fi

# Test imports
echo ""
echo -e "${YELLOW}Testing imports...${NC}"
python3 -c "
import google.generativeai
import sentence_transformers
import chromadb
import fastapi
import sqlalchemy
import psycopg2
print('✓ All imports successful!')
" && echo -e "${GREEN}✓${NC} All packages imported successfully" || {
    echo -e "${RED}✗${NC} Import test failed"
    exit 1
}

echo ""
echo "=========================================="
echo -e "${GREEN}Setup Complete!${NC}"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Run: python db_setup.py (to initialize database)"
echo "3. Run: python main.py (to start the application)"
echo ""
echo "To activate the environment in the future:"
echo "  source .venv/bin/activate"
echo ""

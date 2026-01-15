#!/bin/bash

# CoronavirOSINT Setup Script
# Automated installation and configuration

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║         CoronavirOSINT Installation Script                ║"
echo "║         COVID-19 Intelligence Platform Setup               ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Check Python version
echo -e "${CYAN}[*] Checking Python installation...${NC}"
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
    echo -e "${GREEN}[✓] Python 3 found (version $PYTHON_VERSION)${NC}"
else
    echo -e "${RED}[✗] Python 3 not found. Please install Python 3.6 or higher.${NC}"
    exit 1
fi

# Check pip
echo -e "${CYAN}[*] Checking pip installation...${NC}"
if command -v pip3 &> /dev/null; then
    echo -e "${GREEN}[✓] pip3 found${NC}"
else
    echo -e "${RED}[✗] pip3 not found. Please install pip3.${NC}"
    exit 1
fi

# Install dependencies
echo -e "${CYAN}[*] Installing Python dependencies...${NC}"
pip3 install -r requirements.txt --quiet

if [ $? -eq 0 ]; then
    echo -e "${GREEN}[✓] Dependencies installed successfully${NC}"
else
    echo -e "${RED}[✗] Failed to install dependencies${NC}"
    exit 1
fi

# Make script executable
echo -e "${CYAN}[*] Setting executable permissions...${NC}"
chmod +x CoronavirOSINT.py

if [ $? -eq 0 ]; then
    echo -e "${GREEN}[✓] Permissions set successfully${NC}"
else
    echo -e "${YELLOW}[!] Warning: Could not set permissions${NC}"
fi

# Test API connectivity
echo -e "${CYAN}[*] Testing API connectivity...${NC}"
if command -v curl &> /dev/null; then
    HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" \
        -H "x-rapidapi-host: covid-19-statistics.p.rapidapi.com" \
        -H "x-rapidapi-key: d4c94601b8msh79d994f9ac7e748p1b19b0jsnf9633ab98bc9" \
        "https://covid-19-statistics.p.rapidapi.com/regions")
    
    if [ "$HTTP_CODE" -eq 200 ]; then
        echo -e "${GREEN}[✓] API connection successful${NC}"
    else
        echo -e "${YELLOW}[!] Warning: API returned HTTP $HTTP_CODE${NC}"
        echo -e "${YELLOW}    The tool may still work, but API access might be limited${NC}"
    fi
else
    echo -e "${YELLOW}[!] curl not found, skipping API test${NC}"
fi

# Create data directory
echo -e "${CYAN}[*] Creating data directory...${NC}"
mkdir -p data
echo -e "${GREEN}[✓] Data directory created${NC}"

# Setup complete
echo ""
echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║            Setup Complete!                                 ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${CYAN}To run CoronavirOSINT:${NC}"
echo -e "  ${YELLOW}python3 CoronavirOSINT.py${NC}"
echo ""
echo -e "${CYAN}Or directly:${NC}"
echo -e "  ${YELLOW}./CoronavirOSINT.py${NC}"
echo ""
echo -e "${CYAN}For ProxyChains integration:${NC}"
echo -e "  ${YELLOW}proxychains python3 CoronavirOSINT.py${NC}"
echo ""
echo -e "${CYAN}Documentation:${NC}"
echo -e "  ${YELLOW}cat README.md${NC}"
echo ""
echo -e "${GREEN}Happy hunting! Stay safe.${NC}"
echo ""

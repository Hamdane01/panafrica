#!/bin/bash

# Script de test des endpoints PDF
# Campus Afrique API

echo "🚀 Test des endpoints de génération PDF"
echo "========================================"
echo ""

# Couleurs
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# URL de base
BASE_URL="http://localhost:8000"

echo -e "${BLUE}📝 Test 1: Endpoint racine${NC}"
curl -s $BASE_URL | python3 -m json.tool
echo ""
echo ""

echo -e "${BLUE}📄 Test 2: Téléchargement PDF API v1${NC}"
echo "URL: $BASE_URL/api/v1/docs/pdf"
curl -o /tmp/api_v1_docs.pdf $BASE_URL/api/v1/docs/pdf

if [ -f /tmp/api_v1_docs.pdf ]; then
    FILE_SIZE=$(stat -f%z /tmp/api_v1_docs.pdf 2>/dev/null || stat -c%s /tmp/api_v1_docs.pdf 2>/dev/null)
    echo -e "${GREEN}✅ PDF v1 téléchargé avec succès !${NC}"
    echo "   Taille: $FILE_SIZE bytes"
    echo "   Emplacement: /tmp/api_v1_docs.pdf"
else
    echo -e "${RED}❌ Échec du téléchargement PDF v1${NC}"
fi
echo ""
echo ""

echo -e "${BLUE}📄 Test 3: Téléchargement PDF API v2${NC}"
echo "URL: $BASE_URL/api/v2/docs/pdf"
curl -o /tmp/api_v2_docs.pdf $BASE_URL/api/v2/docs/pdf

if [ -f /tmp/api_v2_docs.pdf ]; then
    FILE_SIZE=$(stat -f%z /tmp/api_v2_docs.pdf 2>/dev/null || stat -c%s /tmp/api_v2_docs.pdf 2>/dev/null)
    echo -e "${GREEN}✅ PDF v2 téléchargé avec succès !${NC}"
    echo "   Taille: $FILE_SIZE bytes"
    echo "   Emplacement: /tmp/api_v2_docs.pdf"
else
    echo -e "${RED}❌ Échec du téléchargement PDF v2${NC}"
fi
echo ""
echo ""

echo "========================================"
echo -e "${GREEN}✅ Tests terminés !${NC}"
echo ""
echo "Pour ouvrir les PDFs:"
echo "  - Linux: xdg-open /tmp/api_v1_docs.pdf"
echo "  - macOS: open /tmp/api_v1_docs.pdf"
echo "  - Windows: start /tmp/api_v1_docs.pdf"

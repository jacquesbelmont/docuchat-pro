#!/bin/bash

# Script de Deploy Automático - Vercel
# Para DocuChat Pro Frontend

echo "🚀 Preparando Deploy Frontend para Vercel..."
echo ""

# Cores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# 1. Verificar se estamos na pasta correta
if [ ! -d "frontend" ]; then
    echo -e "${RED}❌ Pasta 'frontend' não encontrada${NC}"
    echo "Execute este script na raiz do projeto"
    exit 1
fi

# 2. Criar vercel.json
echo -e "${BLUE}⚙️  Criando vercel.json...${NC}"
cat > vercel.json << 'EOF'
{
  "version": 2,
  "name": "docuchat-frontend",
  "builds": [
    {
      "src": "frontend/**",
      "use": "@vercel/static"
    }
  ],
  "routes": [
    {
      "src": "/css/(.*)",
      "dest": "/frontend/css/$1"
    },
    {
      "src": "/js/(.*)",
      "dest": "/frontend/js/$1"
    },
    {
      "src": "/(.*)",
      "dest": "/frontend/$1"
    }
  ],
  "headers": [
    {
      "source": "/(.*)",
      "headers": [
        {
          "key": "Access-Control-Allow-Origin",
          "value": "*"
        }
      ]
    }
  ]
}
EOF
echo -e "${GREEN}✅ vercel.json criado${NC}"

# 3. Verificar instalação do Vercel CLI
echo -e "${BLUE}🔍 Verificando Vercel CLI...${NC}"
if ! command -v vercel &> /dev/null; then
    echo -e "${YELLOW}⚠️  Vercel CLI não instalado${NC}"
    echo ""
    read -p "Deseja instalar Vercel CLI? (s/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Ss]$ ]]; then
        echo -e "${BLUE}📦 Instalando Vercel CLI...${NC}"
        npm install -g vercel
        if [ $? -ne 0 ]; then
            echo -e "${RED}❌ Falha ao instalar Vercel CLI${NC}"
            echo ""
            echo "Instale manualmente:"
            echo "  npm install -g vercel"
            echo ""
            echo "Ou use o deploy via website:"
            echo "  https://vercel.com/new"
            exit 1
        fi
    else
        echo ""
        echo -e "${BLUE}📋 Deploy Manual via Website:${NC}"
        echo ""
        echo "1. Acesse: https://vercel.com/new"
        echo "2. Conecte seu repositório GitHub"
        echo "3. Configure:"
        echo "   - Framework Preset: Other"
        echo "   - Root Directory: frontend"
        echo "   - Build Command: (deixe vazio)"
        echo "   - Output Directory: ."
        echo "4. Clique em 'Deploy'"
        echo ""
        exit 0
    fi
fi
echo -e "${GREEN}✅ Vercel CLI instalado${NC}"

# 4. Perguntar URL do backend
echo ""
echo -e "${YELLOW}⚙️  CONFIGURAÇÃO${NC}"
echo ""
read -p "Digite a URL do seu backend (ex: https://docuchat.onrender.com): " BACKEND_URL

if [ -z "$BACKEND_URL" ]; then
    echo -e "${RED}❌ URL do backend é obrigatória${NC}"
    exit 1
fi

# Remover trailing slash
BACKEND_URL="${BACKEND_URL%/}"

# 5. Atualizar URLs no frontend
echo -e "${BLUE}🔧 Atualizando URLs do frontend...${NC}"

# Atualizar app.js
if [ -f "frontend/js/app.js" ]; then
    sed -i.bak "s|const API_BASE_URL = 'http://localhost:8000/api/v1'|const API_BASE_URL = '${BACKEND_URL}/api/v1'|g" frontend/js/app.js
    rm -f frontend/js/app.js.bak
    echo -e "${GREEN}✅ app.js atualizado${NC}"
fi

# Atualizar dashboard.js
if [ -f "frontend/js/dashboard.js" ]; then
    sed -i.bak "s|const API_BASE_URL = 'http://localhost:8000/api/v1'|const API_BASE_URL = '${BACKEND_URL}/api/v1'|g" frontend/js/dashboard.js
    rm -f frontend/js/dashboard.js.bak
    echo -e "${GREEN}✅ dashboard.js atualizado${NC}"
fi

# 6. Commit mudanças
echo -e "${BLUE}💾 Commitando mudanças...${NC}"
git add .
git commit -m "Update frontend URLs for production" || echo "Nada para commitar"

# 7. Login no Vercel
echo -e "${BLUE}🔐 Fazendo login no Vercel...${NC}"
vercel login

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Falha no login${NC}"
    exit 1
fi

# 8. Deploy
echo ""
echo -e "${BLUE}🚀 Iniciando deploy...${NC}"
echo ""

cd frontend
vercel --prod

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Falha no deploy${NC}"
    exit 1
fi

# 9. Sucesso
echo ""
echo -e "${GREEN}🎉 Deploy concluído com sucesso!${NC}"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BLUE}📋 INFORMAÇÕES DO DEPLOY:${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Backend URL: ${BACKEND_URL}"
echo "Frontend URL: (veja acima no output do Vercel)"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BLUE}🔗 PRÓXIMOS PASSOS:${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1. Acesse sua aplicação na URL fornecida"
echo "2. Teste todas as funcionalidades"
echo "3. Configure domínio customizado (opcional):"
echo "   vercel domains add seu-dominio.com"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BLUE}⚙️  GERENCIAR DEPLOY:${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Dashboard: https://vercel.com/dashboard"
echo "Logs: vercel logs"
echo "Revert: vercel rollback"
echo ""
echo -e "${GREEN}✨ Sua aplicação está online!${NC}"

#!/bin/bash

# Script de Deploy Automático - Render
# Para DocuChat Pro

echo "🚀 Preparando Deploy para Render..."
echo ""

# Cores para output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Função para verificar erros
check_error() {
    if [ $? -ne 0 ]; then
        echo -e "${RED}❌ Erro: $1${NC}"
        exit 1
    fi
}

# 1. Verificar Git
echo -e "${BLUE}📋 Verificando Git...${NC}"
if ! command -v git &> /dev/null; then
    echo -e "${RED}❌ Git não está instalado${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Git OK${NC}"

# 2. Verificar se estamos em um repositório
if [ ! -d .git ]; then
    echo -e "${BLUE}📦 Inicializando repositório Git...${NC}"
    git init
    check_error "Falha ao inicializar Git"
fi

# 3. Criar/atualizar .gitignore
echo -e "${BLUE}📝 Configurando .gitignore...${NC}"
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# Environment
.env
.env.local

# Database
*.db
*.sqlite
*.sqlite3

# IDE
.vscode/
.idea/
*.swp

# Logs
*.log

# OS
.DS_Store
Thumbs.db
EOF
echo -e "${GREEN}✅ .gitignore criado${NC}"

# 4. Criar requirements.txt na raiz (se não existir)
if [ ! -f requirements.txt ]; then
    if [ -f backend/requirements.txt ]; then
        echo -e "${BLUE}📦 Copiando requirements.txt...${NC}"
        cp backend/requirements.txt ./requirements.txt
    else
        echo -e "${BLUE}📦 Criando requirements.txt...${NC}"
        cat > requirements.txt << 'EOF'
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
openai==1.3.5
sqlalchemy==2.0.23
requests==2.31.0
python-dotenv==1.0.0
python-multipart==0.0.6
aiohttp==3.9.1
pandas==2.1.3
numpy==1.26.2
loguru==0.7.2
EOF
    fi
fi
echo -e "${GREEN}✅ requirements.txt OK${NC}"

# 5. Criar render.yaml
echo -e "${BLUE}⚙️  Criando configuração do Render...${NC}"
cat > render.yaml << 'EOF'
services:
  # Backend API
  - type: web
    name: docuchat-backend
    env: python
    region: oregon
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn backend.main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: PYTHON_VERSION
        value: 3.11
      - key: OPENAI_API_KEY
        sync: false
      - key: SECRET_KEY
        generateValue: true
    healthCheckPath: /health

  # Database (opcional)
  - type: pserv
    name: docuchat-db
    env: docker
    region: oregon
    plan: free
    disk:
      name: docuchat-data
      mountPath: /var/lib/postgresql/data
      sizeGB: 1
EOF
echo -e "${GREEN}✅ render.yaml criado${NC}"

# 6. Criar Procfile (backup)
echo -e "${BLUE}📄 Criando Procfile...${NC}"
echo "web: uvicorn backend.main:app --host 0.0.0.0 --port \$PORT" > Procfile
echo -e "${GREEN}✅ Procfile criado${NC}"

# 7. Verificar arquivos críticos
echo -e "${BLUE}🔍 Verificando arquivos críticos...${NC}"
critical_files=(
    "backend/main.py"
    "requirements.txt"
)

for file in "${critical_files[@]}"; do
    if [ ! -f "$file" ]; then
        echo -e "${RED}❌ Arquivo crítico não encontrado: $file${NC}"
        exit 1
    fi
done
echo -e "${GREEN}✅ Todos os arquivos críticos presentes${NC}"

# 8. Adicionar tudo ao Git
echo -e "${BLUE}📦 Adicionando arquivos ao Git...${NC}"
git add .
check_error "Falha ao adicionar arquivos"

# 9. Commit
echo -e "${BLUE}💾 Criando commit...${NC}"
git commit -m "Deploy to Render - $(date +%Y-%m-%d)" || echo "Nada para commitar"

# 10. Verificar remote
echo -e "${BLUE}🔗 Verificando remote...${NC}"
if ! git remote | grep -q 'origin'; then
    echo -e "${RED}⚠️  Remote 'origin' não configurado${NC}"
    echo ""
    echo "Por favor, configure seu repositório GitHub:"
    echo "1. Crie um repositório em: https://github.com/new"
    echo "2. Execute:"
    echo "   git remote add origin https://github.com/SEU-USUARIO/SEU-REPO.git"
    echo "   git push -u origin main"
else
    echo -e "${GREEN}✅ Remote configurado${NC}"
    
    # Perguntar se quer fazer push
    read -p "Fazer push para GitHub? (s/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Ss]$ ]]; then
        echo -e "${BLUE}⬆️  Enviando para GitHub...${NC}"
        git push origin main
        check_error "Falha ao fazer push"
        echo -e "${GREEN}✅ Push concluído${NC}"
    fi
fi

# 11. Instruções finais
echo ""
echo -e "${GREEN}🎉 Preparação concluída!${NC}"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BLUE}📋 PRÓXIMOS PASSOS:${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1. Acesse: https://render.com"
echo "2. Clique em 'Get Started' (use GitHub para login)"
echo "3. Clique em 'New +' → 'Web Service'"
echo "4. Conecte seu repositório GitHub"
echo "5. Render detectará automaticamente o render.yaml"
echo "6. Configure as variáveis de ambiente:"
echo "   - OPENAI_API_KEY = sua-chave-aqui"
echo "7. Clique em 'Create Web Service'"
echo "8. Aguarde ~5-10 minutos para o deploy"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BLUE}🔗 LINKS ÚTEIS:${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Render Dashboard: https://dashboard.render.com"
echo "Documentação: https://render.com/docs"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BLUE}⚙️  APÓS O DEPLOY:${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1. Copie a URL do seu backend (ex: https://docuchat.onrender.com)"
echo "2. Atualize frontend/js/app.js:"
echo "   const API_BASE_URL = 'https://SUA-URL.onrender.com/api/v1';"
echo "3. Faça commit e push das mudanças"
echo "4. Deploy do frontend (Vercel ou GitHub Pages)"
echo ""
echo -e "${GREEN}✨ Boa sorte com o deploy!${NC}"

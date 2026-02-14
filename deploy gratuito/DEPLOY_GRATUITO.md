# 🚀 Guia Completo: Deploy Gratuito do DocuChat Pro

## 📋 Visão Geral

Vou mostrar 3 opções GRATUITAS para colocar seu DocuChat Pro online:

1. **Vercel** (Recomendado - Mais Fácil)
2. **Render** (Backend + Frontend)
3. **Railway** (Alternativa ao Render)

---

## ✅ OPÇÃO 1: Vercel (Mais Fácil e Rápido)

### Pré-requisitos
- Projeto no GitHub
- Conta Vercel (grátis)

### Passo 1: Preparar o Projeto

Crie arquivo `vercel.json` na raiz do projeto:

```json
{
  "version": 2,
  "builds": [
    {
      "src": "backend/main.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "backend/main.py"
    }
  ]
}
```

Crie arquivo `requirements.txt` na raiz (copie do backend):

```bash
cp backend/requirements.txt ./requirements.txt
```

### Passo 2: Deploy na Vercel

**Via Site:**
1. Acesse: https://vercel.com
2. Clique em "Sign Up" (use GitHub)
3. Clique em "New Project"
4. Importe seu repositório GitHub
5. Configure:
   - Framework Preset: Other
   - Root Directory: `./`
   - Build Command: `pip install -r requirements.txt`
   - Output Directory: `public`
6. Adicione variáveis de ambiente:
   - `OPENAI_API_KEY` = sua-chave
   - `SECRET_KEY` = sua-chave-secreta
7. Clique em "Deploy"

**Via CLI:**
```bash
# Instale Vercel CLI
npm i -g vercel

# Na pasta do projeto
vercel login
vercel

# Siga as instruções
# Deploy: vercel --prod
```

### Passo 3: Atualizar Frontend

Edite `frontend/js/app.js`:

```javascript
// Substitua:
const API_BASE_URL = 'http://localhost:8000/api/v1';

// Por:
const API_BASE_URL = 'https://seu-projeto.vercel.app/api/v1';
```

### URL Final
Seu projeto estará em: `https://seu-projeto.vercel.app`

---

## ✅ OPÇÃO 2: Render (Recomendado para Backend Pesado)

### Pré-requisitos
- Projeto no GitHub
- Conta Render (grátis)

### Passo 1: Deploy do Backend

1. Acesse: https://render.com
2. Clique em "Get Started" (use GitHub)
3. Clique em "New +" → "Web Service"
4. Conecte seu repositório GitHub
5. Configure:

**Settings:**
```
Name: docuchat-backend
Region: Oregon (US West)
Branch: main
Root Directory: backend
Runtime: Python 3
Build Command: pip install -r requirements.txt
Start Command: uvicorn main:app --host 0.0.0.0 --port $PORT
```

**Environment Variables:**
```
OPENAI_API_KEY=sua-chave-aqui
SECRET_KEY=sua-chave-secreta
PYTHON_VERSION=3.11
```

**Plan:**
- Free (0$/month)

6. Clique em "Create Web Service"

### Passo 2: Deploy do Frontend

**Opção A: Render Static Site**

1. No Render, clique "New +" → "Static Site"
2. Conecte repositório
3. Configure:
```
Name: docuchat-frontend
Branch: main
Root Directory: frontend
Build Command: (deixe vazio)
Publish Directory: .
```
4. Clique em "Create Static Site"

**Opção B: GitHub Pages**

1. No repositório GitHub, vá em Settings → Pages
2. Source: Deploy from a branch
3. Branch: main, folder: /frontend
4. Save

### Passo 3: Conectar Frontend ao Backend

Edite `frontend/js/app.js`:

```javascript
const API_BASE_URL = 'https://docuchat-backend.onrender.com/api/v1';
```

Edite `frontend/js/dashboard.js`:

```javascript
const API_BASE_URL = 'https://docuchat-backend.onrender.com/api/v1';
```

**Commit e push:**
```bash
git add .
git commit -m "Update API URLs for production"
git push
```

### URLs Finais
- **Backend:** `https://docuchat-backend.onrender.com`
- **Frontend:** `https://docuchat-frontend.onrender.com`
- **API Docs:** `https://docuchat-backend.onrender.com/docs`

---

## ✅ OPÇÃO 3: Railway (Alternativa Moderna)

### Passo 1: Deploy

1. Acesse: https://railway.app
2. "Start a New Project"
3. "Deploy from GitHub repo"
4. Selecione seu repositório
5. Railway detecta automaticamente Python

### Passo 2: Configure

**Variáveis de Ambiente:**
```
OPENAI_API_KEY=sua-chave
SECRET_KEY=sua-chave-secreta
PORT=8000
```

**Adicione arquivo `railway.json`:**
```json
{
  "$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS",
    "buildCommand": "pip install -r backend/requirements.txt"
  },
  "deploy": {
    "startCommand": "uvicorn backend.main:app --host 0.0.0.0 --port $PORT",
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

### Passo 3: Domínio

Railway gera automaticamente:
- `https://seu-projeto.up.railway.app`

---

## 🔧 Ajustes Necessários no Código

### 1. CORS no Backend

Edite `backend/main.py`:

```python
# CORS - Adicione seus domínios
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://seu-projeto.vercel.app",
        "https://docuchat-frontend.onrender.com",
        "https://seu-usuario.github.io"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 2. Database em Produção

**Para SQLite (simples):**
- Funciona, mas dados resetam no Render/Vercel free tier
- Use para demo/teste

**Para PostgreSQL (recomendado):**

1. No Render, adicione PostgreSQL (grátis):
   - Dashboard → New → PostgreSQL
   - Copie a "External Database URL"

2. Atualize `.env` ou environment variables:
```
DATABASE_URL=postgresql://user:pass@host:5432/db
```

3. No código, use SQLAlchemy com PostgreSQL

---

## 🎯 Recomendação Final

**Para seu caso (DocuChat Pro):**

### Setup Ideal GRATUITO:

1. **Backend:** Render Web Service
   - Limite: 750h/mês (suficiente)
   - Sleep após inatividade (15 min)
   - URL: `https://docuchat.onrender.com`

2. **Frontend:** Vercel
   - Sempre ativo
   - CDN global
   - URL: `https://docuchat.vercel.app`

3. **Database:** Render PostgreSQL
   - 1 GB storage grátis
   - Backups automáticos

---

## 📝 Passo a Passo Completo (Recomendado)

### 1. Prepare o Projeto

```bash
# Clone ou vá para pasta do projeto
cd seu-projeto

# Crie .gitignore se não tiver
echo "venv/
__pycache__/
*.pyc
.env
*.db" > .gitignore

# Commit
git add .
git commit -m "Prepare for deployment"
git push origin main
```

### 2. Deploy Backend no Render

```
1. https://render.com → Sign up
2. New → Web Service
3. Connect GitHub repo
4. Configure:
   - Root: backend
   - Build: pip install -r requirements.txt
   - Start: uvicorn main:app --host 0.0.0.0 --port $PORT
   - Add env vars: OPENAI_API_KEY, SECRET_KEY
5. Create Web Service
6. Espere ~5 minutos
7. Copie URL: https://seu-app.onrender.com
```

### 3. Atualizar Frontend

```bash
# Edite frontend/js/app.js e dashboard.js
# Substitua localhost por URL do Render

# Exemplo:
const API_BASE_URL = 'https://seu-app.onrender.com/api/v1';
```

### 4. Deploy Frontend no Vercel

```bash
# Instale Vercel CLI
npm i -g vercel

# Na pasta frontend
cd frontend
vercel login
vercel

# Ou via site:
# https://vercel.com → New Project → Import frontend/
```

### 5. Teste

```bash
# Teste o backend
curl https://seu-app.onrender.com/health

# Acesse o frontend
# https://seu-frontend.vercel.app
```

---

## ⚠️ Limitações Free Tier

### Render Free
- ✅ 750 horas/mês (suficiente)
- ❌ Sleep após 15 min inatividade
- ❌ Reboot diário
- ❌ 512 MB RAM

### Vercel Free
- ✅ Sempre ativo
- ✅ 100 GB bandwidth/mês
- ✅ Deploy automático
- ❌ Serverless (não mantém estado)

### Railway Free
- ✅ $5 crédito/mês
- ✅ Sempre ativo
- ❌ Acaba crédito rápido com muitas requests

---

## 🚀 Extras

### Domínio Customizado (Grátis)

**Freenom (domínios .tk, .ml, .ga):**
1. https://freenom.com
2. Registre domínio grátis
3. No Render/Vercel: Settings → Custom Domain
4. Adicione seu domínio

### Monitoramento Grátis

**UptimeRobot:**
1. https://uptimerobot.com
2. Add Monitor
3. URL: seu-backend.onrender.com/health
4. Alerta por email se cair

### Analytics Grátis

**Google Analytics:**
1. Crie conta GA4
2. Adicione tracking code no frontend
3. Monitore acessos

---

## 🐛 Troubleshooting

### Backend não inicia

```bash
# Verifique logs no Render
# Dashboard → Logs

# Causas comuns:
- requirements.txt incorreto
- OPENAI_API_KEY não configurada
- Port binding incorreto (use $PORT)
```

### Frontend não conecta

```bash
# Verifique CORS no backend
# Verifique se API_BASE_URL está correto
# Teste direto: curl https://backend.onrender.com/health
```

### App "dormindo"

```bash
# Render Free tier dorme após 15 min
# Solução: Use UptimeRobot para ping a cada 5 min
# Ou: Upgrade para Render Starter ($7/mês)
```

---

## ✅ Checklist Final

Antes de considerar pronto:

- [ ] Backend responde em `/health`
- [ ] API docs acessível em `/docs`
- [ ] Frontend carrega corretamente
- [ ] Chat IA funciona
- [ ] Vision API funciona
- [ ] Dashboard carrega métricas
- [ ] Sem erros CORS
- [ ] HTTPS funcionando
- [ ] Variáveis de ambiente configuradas
- [ ] Logs sem erros críticos

---

## 🎉 Pronto!

Seu DocuChat Pro estará online e acessível 24/7 gratuitamente!

**URLs típicas:**
- Backend: `https://docuchat.onrender.com`
- Frontend: `https://docuchat.vercel.app`
- API Docs: `https://docuchat.onrender.com/docs`

---

## 📧 Suporte

Se tiver problemas:
1. Verifique logs da plataforma
2. Teste endpoints individualmente
3. Confira variáveis de ambiente
4. Revise CORS no backend

**Documentação oficial:**
- Render: https://render.com/docs
- Vercel: https://vercel.com/docs
- Railway: https://docs.railway.app

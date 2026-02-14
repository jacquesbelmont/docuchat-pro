# 🎯 GUIA RÁPIDO: Colocar DocuChat Pro Online (5 Passos)

## ✨ Método Mais Simples e Grátis

Vou mostrar o caminho mais fácil para você colocar seu projeto online **agora**.

---

## 📦 PASSO 1: Subir no GitHub (5 minutos)

### Se ainda não está no GitHub:

```bash
# 1. Na pasta do seu projeto
cd seu-projeto

# 2. Inicialize Git
git init

# 3. Adicione arquivos
git add .

# 4. Primeiro commit
git commit -m "Initial commit: DocuChat Pro"

# 5. Crie repositório no GitHub
# Acesse: https://github.com/new
# Nome: docuchat-pro
# Público ou Privado

# 6. Conecte e envie
git remote add origin https://github.com/SEU-USUARIO/docuchat-pro.git
git branch -M main
git push -u origin main
```

✅ **Pronto!** Código está no GitHub.

---

## 🚀 PASSO 2: Deploy Backend no Render (10 minutos)

### 2.1 Acesse Render

1. Vá em: **https://render.com**
2. Clique em **"Get Started"**
3. Faça login com **GitHub**

### 2.2 Criar Web Service

1. Clique em **"New +"** (canto superior direito)
2. Selecione **"Web Service"**
3. Clique em **"Connect"** no seu repositório
4. Se não aparecer, clique em **"Configure account"** e autorize

### 2.3 Configurar Service

**Name:** `docuchat-backend` (ou qualquer nome)

**Region:** `Oregon (US West)` (ou mais próximo)

**Branch:** `main`

**Root Directory:** `backend`

**Runtime:** `Python 3`

**Build Command:**
```
pip install -r requirements.txt
```

**Start Command:**
```
uvicorn main:app --host 0.0.0.0 --port $PORT
```

### 2.4 Environment Variables

Clique em **"Advanced"** e adicione:

| Key | Value |
|-----|-------|
| `OPENAI_API_KEY` | sua-chave-openai-aqui |
| `SECRET_KEY` | qualquer-string-aleatoria-aqui |
| `PYTHON_VERSION` | `3.11` |

### 2.5 Deploy

1. Escolha **"Free"** plan
2. Clique em **"Create Web Service"**
3. **Aguarde 5-10 minutos** (vai aparecer os logs)

### 2.6 Copie a URL

Quando terminar, você verá:
```
Your service is live at https://docuchat-backend-xxxx.onrender.com
```

**Copie essa URL!** Você vai precisar dela.

✅ **Pronto!** Backend está online.

---

## 🌐 PASSO 3: Atualizar Frontend (2 minutos)

### 3.1 Editar app.js

Abra o arquivo: `frontend/js/app.js`

Encontre a linha:
```javascript
const API_BASE_URL = 'http://localhost:8000/api/v1';
```

Substitua por:
```javascript
const API_BASE_URL = 'https://SUA-URL-DO-RENDER.onrender.com/api/v1';
```

**Exemplo:**
```javascript
const API_BASE_URL = 'https://docuchat-backend-xxxx.onrender.com/api/v1';
```

### 3.2 Editar dashboard.js

Abra o arquivo: `frontend/js/dashboard.js`

Faça a mesma substituição:
```javascript
const API_BASE_URL = 'https://SUA-URL-DO-RENDER.onrender.com/api/v1';
```

### 3.3 Commit e Push

```bash
git add .
git commit -m "Update API URLs for production"
git push origin main
```

✅ **Pronto!** Frontend configurado.

---

## 🎨 PASSO 4: Deploy Frontend no Vercel (5 minutos)

### Opção A: Via Site (Mais Fácil)

1. Acesse: **https://vercel.com**
2. Clique em **"Sign Up"**
3. Escolha **"Continue with GitHub"**
4. Autorize o Vercel
5. Clique em **"New Project"**
6. Selecione seu repositório **docuchat-pro**
7. Configure:
   - **Framework Preset:** Other
   - **Root Directory:** `frontend`
   - **Build Command:** (deixe vazio)
   - **Output Directory:** `.`
8. Clique em **"Deploy"**
9. Aguarde 2-3 minutos

### Opção B: Via Terminal (Alternativa)

```bash
# Instale Vercel CLI
npm install -g vercel

# Na pasta do projeto
cd frontend

# Login
vercel login

# Deploy
vercel --prod
```

### Copie a URL

Você verá:
```
✅ Production: https://docuchat-pro-xxxx.vercel.app
```

✅ **Pronto!** Frontend está online.

---

## 🎯 PASSO 5: Testar Tudo (3 minutos)

### 5.1 Teste o Backend

Acesse no navegador:
```
https://SEU-BACKEND.onrender.com/docs
```

Você deve ver a documentação da API.

### 5.2 Teste o Frontend

Acesse:
```
https://SEU-FRONTEND.vercel.app
```

### 5.3 Teste Funcionalidades

1. **Chat IA:**
   - Digite uma mensagem
   - Deve responder (pode demorar ~10s na primeira vez - Render está "acordando")

2. **Dashboard:**
   - Acesse `/dashboard.html`
   - Veja as métricas

3. **API Direta:**
   ```bash
   curl https://SEU-BACKEND.onrender.com/health
   ```

✅ **Tudo funcionando!** 🎉

---

## 📝 URLs Finais

Anote suas URLs:

```
Backend API: https://docuchat-backend-xxxx.onrender.com
Frontend: https://docuchat-pro-xxxx.vercel.app
API Docs: https://docuchat-backend-xxxx.onrender.com/docs
```

---

## ⚠️ Atenções Importantes

### 1. Primeira Requisição Demora

**Por quê?** Render Free tier "dorme" após 15 min de inatividade.

**Solução:** Primeira requisição demora ~30 segundos. Depois é rápido.

### 2. Limites do Free Tier

**Render:**
- ✅ 750 horas/mês (suficiente)
- ⚠️ Dorme após 15 min de inatividade
- ⚠️ 512 MB RAM

**Vercel:**
- ✅ Sempre ativo
- ✅ 100 GB bandwidth/mês
- ✅ Deploy automático

### 3. Melhorar Performance

**Ping automático para manter acordado:**

1. Acesse: https://uptimerobot.com (grátis)
2. Adicione monitor:
   - URL: `https://seu-backend.onrender.com/health`
   - Intervalo: 5 minutos
3. Pronto! App sempre acordado.

---

## 🎨 Customizações Opcionais

### Domínio Próprio (Grátis)

**Freenom (domínios .tk, .ml, .ga):**

1. https://freenom.com
2. Registre domínio grátis
3. No Vercel: Settings → Domains → Add
4. Configure DNS conforme instruções

### Analytics (Grátis)

**Google Analytics:**

1. Crie conta: https://analytics.google.com
2. Pegue código de rastreamento
3. Adicione em `frontend/index.html` antes de `</head>`:
```html
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXXXXX"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-XXXXXXXXXX');
</script>
```

---

## 🐛 Problemas Comuns

### Backend não responde

**Causa:** Está dormindo (free tier)

**Solução:**
1. Aguarde 30 segundos
2. Ou configure UptimeRobot (acima)

### Erro CORS

**Causa:** URL do backend errada ou CORS não configurado

**Solução:**
1. Verifique se URL no frontend está correta
2. Verifique CORS no `backend/main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Ou liste seus domínios
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Chat não responde

**Causas possíveis:**
1. OPENAI_API_KEY não configurada
2. Backend dormindo
3. Sem créditos na OpenAI

**Soluções:**
1. Verifique env vars no Render
2. Aguarde 30s
3. Verifique saldo: https://platform.openai.com/account/usage

---

## 🎉 Pronto!

Seu **DocuChat Pro** está:
- ✅ Online 24/7
- ✅ Grátis
- ✅ Com HTTPS
- ✅ Deploy automático (via GitHub)

### Compartilhe:

```
Meu projeto está online!
🔗 https://docuchat-pro.vercel.app

Backend API: https://docuchat-backend.onrender.com
Código: https://github.com/SEU-USUARIO/docuchat-pro
```

---

## 📧 Precisa de Ajuda?

Se algo não funcionar:

1. **Verifique logs:**
   - Render: Dashboard → Logs
   - Vercel: Dashboard → Deployments → View Logs

2. **Teste endpoints isoladamente:**
   ```bash
   # Backend health
   curl https://seu-backend.onrender.com/health
   
   # API docs
   abrir https://seu-backend.onrender.com/docs
   ```

3. **Confira variáveis de ambiente:**
   - Render: Settings → Environment
   - Vercel: Settings → Environment Variables

---

**🚀 Sucesso no deploy! Agora seu projeto está no ar para o mundo ver!**

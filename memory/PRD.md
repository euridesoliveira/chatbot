# ChatBot IA - PRD

## Problem Statement
Criar um chatbot web moderno integrado com IA de código aberto para respostas e perguntas básicas, com layout moderno e clean usando paleta de cores sutis (#667eea, #764ba2, #f093fb, #4facfe).

## Architecture
- **Frontend**: React + CSS (Glassmorphism design)
- **Backend**: FastAPI + Python
- **Database**: MongoDB (chat_messages, chat_sessions)
- **AI Integration**: GPT-4o-mini via emergentintegrations

## Core Requirements
- Card central estilo chat moderno
- Layout responsivo
- Bolhas de mensagem (user/bot)
- Scroll automático
- Gradiente animado no fundo
- Estilo glassmorphism
- Dark/Light mode toggle
- Integração com IA

## What's Been Implemented (Mar 2026)
- ✅ Backend FastAPI com endpoints: /api/health, /api/chat, /api/chat/history
- ✅ Integração GPT-4o-mini para respostas inteligentes
- ✅ Histórico de conversas persistente no MongoDB
- ✅ Frontend React com design glassmorphism
- ✅ Dark mode / Light mode com toggle
- ✅ Animações suaves e micro-interações
- ✅ Sugestões de mensagens na tela inicial
- ✅ Indicador de digitação durante resposta
- ✅ Responsivo para mobile

## API Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| /api/health | GET | Health check |
| /api/chat | POST | Enviar mensagem e receber resposta IA |
| /api/chat/history/{session_id} | GET | Buscar histórico |
| /api/chat/history/{session_id} | DELETE | Limpar conversa |

## User Personas
- Usuários buscando assistência virtual
- Pessoas querendo fazer perguntas gerais
- Usuários testando capacidades de IA

## Backlog (P1/P2)
- P1: Exportar conversa como PDF
- P1: Compartilhar conversa
- P2: Múltiplas sessões/abas de conversa
- P2: Customização do avatar do bot
- P2: Suporte a markdown nas respostas

## Next Tasks
- Adicionar suporte a envio de imagens
- Implementar respostas com formatação rich (markdown)
- Adicionar mais personalidades/modos do bot

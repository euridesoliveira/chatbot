import React, { useState, useEffect, useRef } from 'react';
import { Send, Moon, Sun, Trash2, Bot, User, Sparkles } from 'lucide-react';
import './App.css';

const API_URL = process.env.REACT_APP_BACKEND_URL;

function App() {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isDarkMode, setIsDarkMode] = useState(true);
  const [sessionId, setSessionId] = useState(null);
  const chatLogRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    // Load session from localStorage
    const savedSession = localStorage.getItem('chatSessionId');
    if (savedSession) {
      setSessionId(savedSession);
      loadChatHistory(savedSession);
    }
    
    // Load theme preference
    const savedTheme = localStorage.getItem('chatTheme');
    if (savedTheme) {
      setIsDarkMode(savedTheme === 'dark');
    }
  }, []);

  useEffect(() => {
    document.body.classList.toggle('dark-mode', isDarkMode);
    document.body.classList.toggle('light-mode', !isDarkMode);
    localStorage.setItem('chatTheme', isDarkMode ? 'dark' : 'light');
  }, [isDarkMode]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    if (chatLogRef.current) {
      chatLogRef.current.scrollTop = chatLogRef.current.scrollHeight;
    }
  };

  const loadChatHistory = async (sid) => {
    try {
      const response = await fetch(`${API_URL}/api/chat/history/${sid}`);
      if (response.ok) {
        const data = await response.json();
        const formattedMessages = data.messages.map(msg => ({
          role: msg.role === 'assistant' ? 'bot' : 'user',
          content: msg.content,
          timestamp: msg.timestamp
        }));
        setMessages(formattedMessages);
      }
    } catch (error) {
      console.error('Error loading history:', error);
    }
  };

  const sendMessage = async (e) => {
    e.preventDefault();
    const message = inputValue.trim();
    if (!message || isLoading) return;

    // Add user message
    const userMessage = {
      role: 'user',
      content: message,
      timestamp: new Date().toISOString()
    };
    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      const response = await fetch(`${API_URL}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: message,
          session_id: sessionId
        })
      });

      if (!response.ok) throw new Error('Failed to get response');

      const data = await response.json();
      
      // Save session ID
      if (!sessionId) {
        setSessionId(data.session_id);
        localStorage.setItem('chatSessionId', data.session_id);
      }

      // Add bot response
      const botMessage = {
        role: 'bot',
        content: data.response,
        timestamp: data.timestamp
      };
      setMessages(prev => [...prev, botMessage]);

    } catch (error) {
      console.error('Error:', error);
      const errorMessage = {
        role: 'bot',
        content: 'Desculpe, ocorreu um erro. Tente novamente.',
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
      inputRef.current?.focus();
    }
  };

  const clearChat = async () => {
    if (sessionId) {
      try {
        await fetch(`${API_URL}/api/chat/history/${sessionId}`, {
          method: 'DELETE'
        });
      } catch (error) {
        console.error('Error clearing chat:', error);
      }
    }
    setMessages([]);
    setSessionId(null);
    localStorage.removeItem('chatSessionId');
  };

  const toggleTheme = () => {
    setIsDarkMode(!isDarkMode);
  };

  return (
    <div className={`app-container ${isDarkMode ? 'dark-mode' : 'light-mode'}`}>
      <div className="animated-background"></div>
      
      <div className="chat-container" data-testid="chat-container">
        {/* Header */}
        <div className="chat-header" data-testid="chat-header">
          <div className="header-left">
            <div className="logo-icon">
              <Sparkles size={24} />
            </div>
            <div className="header-title">
              <h1>ChatBot IA</h1>
              <span className="status-indicator">Online</span>
            </div>
          </div>
          <div className="header-actions">
            <button 
              className="icon-btn" 
              onClick={clearChat} 
              title="Limpar conversa"
              data-testid="clear-chat-btn"
            >
              <Trash2 size={20} />
            </button>
            <button 
              className="icon-btn theme-toggle" 
              onClick={toggleTheme} 
              title={isDarkMode ? 'Modo claro' : 'Modo escuro'}
              data-testid="theme-toggle-btn"
            >
              {isDarkMode ? <Sun size={20} /> : <Moon size={20} />}
            </button>
          </div>
        </div>

        {/* Chat Log */}
        <div className="chat-log" ref={chatLogRef} data-testid="chat-log">
          {messages.length === 0 && (
            <div className="welcome-message" data-testid="welcome-message">
              <div className="welcome-icon">
                <Bot size={48} />
              </div>
              <h2>Bem-vindo ao ChatBot IA</h2>
              <p>Olá! Sou seu assistente virtual inteligente. Como posso ajudar você hoje?</p>
              <div className="suggestions">
                <button onClick={() => setInputValue('O que você pode fazer?')} data-testid="suggestion-1">
                  O que você pode fazer?
                </button>
                <button onClick={() => setInputValue('Me conte uma curiosidade')} data-testid="suggestion-2">
                  Me conte uma curiosidade
                </button>
                <button onClick={() => setInputValue('Qual a previsão do tempo?')} data-testid="suggestion-3">
                  Qual a previsão do tempo?
                </button>
              </div>
            </div>
          )}
          
          {messages.map((msg, index) => (
            <div 
              key={index} 
              className={`chat-message ${msg.role}`}
              data-testid={`message-${msg.role}-${index}`}
            >
              <div className="message-avatar">
                {msg.role === 'bot' ? <Bot size={20} /> : <User size={20} />}
              </div>
              <div className="message-content">
                <p>{msg.content}</p>
              </div>
            </div>
          ))}
          
          {isLoading && (
            <div className="chat-message bot loading" data-testid="loading-indicator">
              <div className="message-avatar">
                <Bot size={20} />
              </div>
              <div className="message-content">
                <div className="typing-indicator">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Input Form */}
        <form className="chat-form" onSubmit={sendMessage} data-testid="chat-form">
          <input
            ref={inputRef}
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Digite sua mensagem..."
            disabled={isLoading}
            data-testid="chat-input"
          />
          <button 
            type="submit" 
            disabled={isLoading || !inputValue.trim()}
            data-testid="send-btn"
          >
            <Send size={20} />
            <span>Enviar</span>
          </button>
        </form>
      </div>
    </div>
  );
}

export default App;

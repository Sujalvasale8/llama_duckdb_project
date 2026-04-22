import React, { useState, useEffect, useRef } from 'react';
import { Send, ArrowLeft, Bot, User, Database, Terminal, Download, Droplets, TrendingUp, Paperclip, Settings } from 'lucide-react';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  sql?: string;
}

const ChatInterface = ({ onSend, onBack }: { onSend: (msg: string) => any, onBack: () => void }) => {
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom
  useEffect(() => {
    scrollRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMsg = input.trim();
    setMessages(prev => [...prev, { role: 'user', content: userMsg }]);
    setInput('');
    setIsLoading(true);

    const data = await onSend(userMsg);
    
    if (data) {
      setMessages(prev => [...prev, { 
        role: 'assistant', 
        content: data.response,
        sql: data.sql_query 
      }]);
    }
    setIsLoading(false);
  };

  const quickPrompts = [
    { icon: Droplets, text: "Groundwater extraction in Rajasthan 2023" },
    { icon: TrendingUp, text: "Recharge in Maharashtra 2022" },
    { icon: Droplets, text: "Status of groundwater in Punjab" },
    { icon: TrendingUp, text: "Top 5 overexploited districts" }
  ];

  return (
    <div className="flex flex-col h-screen bg-gradient-to-b from-cyan-50 to-white">
      {/* Top Header */}
      <header className="h-16 bg-white border-b px-6 flex items-center justify-between sticky top-0 z-10">
        <div className="flex items-center gap-4">
          <button onClick={onBack} className="p-2 hover:bg-slate-100 rounded-full transition">
            <ArrowLeft size={20} className="text-slate-600" />
          </button>
          <div className="flex items-center gap-2">
             <div className="w-9 h-9 bg-gradient-to-br from-cyan-500 to-blue-600 rounded-full flex items-center justify-center text-white font-bold text-xs shadow-md ring-1 ring-white/10">AM</div>
            <span className="font-semibold text-slate-800">AquaMitra Assistant</span>
          </div>
        </div>
      </header>

      {/* Messages Window */}
      <div className="flex-1 overflow-y-auto flex flex-col items-center justify-center px-4 md:px-8 py-12">
        {messages.length === 0 ? (
          <div className="w-full max-w-2xl text-center">
            <h1 className="text-4xl font-bold text-cyan-600 mb-4">How can I help today?</h1>
            <p className="text-slate-500 mb-12">Type a command or ask a question</p>

            {/* Quick Prompts Grid */}
            <div className="grid grid-cols-2 gap-4 max-w-lg mx-auto">
              {quickPrompts.map((prompt, idx) => {
                const Icon = prompt.icon;
                return (
                  <button
                    key={idx}
                    onClick={() => {
                      setInput(prompt.text);
                    }}
                    className="bg-white border border-cyan-100 text-cyan-700 px-4 py-3 rounded-full text-sm font-medium hover:bg-cyan-50 transition flex items-center justify-center gap-2 shadow-sm"
                  >
                    <Icon size={18} />
                    {prompt.text}
                  </button>
                );
              })}
            </div>
          </div>
        ) : (
          <div className="w-full max-w-2xl space-y-6">
            {messages.map((msg, idx) => (
              <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className={`max-w-[85%] md:max-w-[70%] flex gap-3 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
                  {/* Avatar */}
                  <div className={`w-8 h-8 rounded-full flex-shrink-0 flex items-center justify-center ${
                    msg.role === 'user' ? 'bg-emerald-500' : 'bg-cyan-500'
                  }`}>
                    {msg.role === 'user' ? <User size={16} className="text-white" /> : <Bot size={16} className="text-white" />}
                  </div>

                  {/* Bubble Content */}
                  <div className="space-y-2">
                    <div className={`p-4 rounded-2xl shadow-sm border ${
                      msg.role === 'user' 
                        ? 'bg-emerald-600 text-white border-emerald-500 rounded-tr-none' 
                        : 'bg-white text-slate-800 border-slate-200 rounded-tl-none'
                    }`}>
                      <p className="text-sm leading-relaxed whitespace-pre-wrap">{msg.content}</p>
                    </div>

                    {/* SQL Accordion (Assistant only) */}
                    {msg.sql && (
                      <details className="group bg-slate-900 rounded-xl overflow-hidden">
                        <summary className="flex items-center gap-2 p-2 text-[10px] text-slate-400 cursor-pointer hover:bg-slate-800 transition uppercase font-bold tracking-widest">
                          <Terminal size={12} /> View Generated Query
                        </summary>
                        <div className="p-3 bg-slate-950 text-cyan-400 font-mono text-[11px] overflow-x-auto border-t border-slate-800">
                          {msg.sql}
                        </div>
                      </details>
                    )}
                  </div>
                </div>
              </div>
            ))}
            {isLoading && (
              <div className="flex gap-3">
                 <div className="w-8 h-8 rounded-full bg-cyan-100 flex items-center justify-center animate-pulse">
                    <Bot size={16} className="text-cyan-400" />
                 </div>
                 <div className="bg-white border border-slate-200 p-4 rounded-2xl rounded-tl-none shadow-sm flex items-center gap-2">
                    <span className="w-1.5 h-1.5 bg-cyan-400 rounded-full animate-bounce" />
                    <span className="w-1.5 h-1.5 bg-cyan-400 rounded-full animate-bounce [animation-delay:0.2s]" />
                    <span className="w-1.5 h-1.5 bg-cyan-400 rounded-full animate-bounce [animation-delay:0.4s]" />
                 </div>
              </div>
            )}
          </div>
        )}
        <div ref={scrollRef} />
      </div>

      {/* Input Form */}
      <div className="p-4 bg-white border-t">
        <form onSubmit={handleSubmit} className="max-w-4xl mx-auto relative group">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Search groundwater databases..."
            className="w-full bg-slate-50 border border-slate-200 p-4 pr-14 rounded-2xl focus:outline-none focus:ring-2 focus:ring-cyan-500 focus:bg-white transition-all shadow-inner"
          />
          <button 
            type="submit" 
            disabled={!input.trim() || isLoading}
            className="absolute right-2 top-2 bottom-2 bg-cyan-500 hover:bg-cyan-600 disabled:bg-slate-300 text-white px-4 rounded-xl transition-all shadow-lg active:scale-95"
          >
            <Send size={18} />
          </button>
        </form>
        <p className="text-[10px] text-center text-slate-400 mt-3 uppercase tracking-tighter">
          Built with LlamaIndex & DuckDB.
        </p>
      </div>
    </div>
  );
};

export default ChatInterface;
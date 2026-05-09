'use client';

import { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, ShieldCheck, Terminal, Trash2, X, Maximize2, Minimize2 } from 'lucide-react';
import api from '@/lib/api';
import { motion, AnimatePresence } from 'framer-motion';

export default function InvestigativeAssistant() {
  const [query, setQuery] = useState('');
  const [messages, setMessages] = useState<any[]>([]);
  const [globalSummary, setGlobalSummary] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [isExpanded, setIsExpanded] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, loading]);

  const handleQuery = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim() || loading) return;

    const userMsg = { role: 'user', content: query };
    setMessages(prev => [...prev, userMsg]);
    setQuery('');
    setLoading(true);

    try {
      const response = await api.post('/chatbot/query', { query });
      const botMsg = { 
        role: 'assistant', 
        content: response.data.answer, 
        citations: response.data.citations 
      };
      setMessages(prev => [...prev, botMsg]);
      if (response.data.global_summary) {
        setGlobalSummary(response.data.global_summary);
      }
    } catch (error) {
      console.error('Chat failed', error);
      setMessages(prev => [...prev, { role: 'assistant', content: 'Forensic retrieval error. Ensure core services are online.' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={`fixed bottom-8 right-8 z-[100] flex flex-col transition-all duration-500 ${
        isExpanded ? 'w-[450px] h-[600px]' : 'w-16 h-16'
    }`}>
      
      {/* Toggle Button */}
      <AnimatePresence>
        {!isExpanded && (
          <motion.button
            layoutId="assistant-bubble"
            onClick={() => setIsExpanded(true)}
            className="w-full h-full rounded-full bg-forensic-accent shadow-[0_0_30px_rgba(0,229,255,0.4)] flex items-center justify-center text-black hover:scale-110 transition-transform active:scale-95"
          >
            <Bot className="w-8 h-8" />
          </motion.button>
        )}
      </AnimatePresence>

      {/* Main Assistant Panel */}
      <AnimatePresence>
        {isExpanded && (
          <motion.div
            layoutId="assistant-bubble"
            className="w-full h-full forensic-glass rounded-2xl flex flex-col shadow-2xl overflow-hidden border-forensic-accent/30"
          >
            {/* Header */}
            <div className="p-4 border-b border-forensic-border bg-forensic-accent/5 flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <div className="p-2 rounded bg-forensic-accent/20">
                  <Terminal className="w-4 h-4 text-forensic-accent" />
                </div>
                <div>
                  <h3 className="text-xs font-display font-bold text-white uppercase tracking-wider">Investigative Assistant</h3>
                  <div className="flex items-center text-[8px] font-mono text-forensic-safe uppercase">
                    <div className="w-1.5 h-1.5 rounded-full bg-forensic-safe mr-1.5 animate-pulse" />
                    RAG Core: Indexed
                  </div>
                </div>
              </div>
              <div className="flex items-center space-x-2">
                 <button onClick={() => setMessages([])} className="p-1.5 text-forensic-muted hover:text-red-400 transition-colors">
                    <Trash2 className="w-3.5 h-3.5" />
                 </button>
                 <button onClick={() => setIsExpanded(false)} className="p-1.5 text-forensic-muted hover:text-white transition-colors">
                    <X className="w-3.5 h-3.5" />
                 </button>
              </div>
            </div>

            {/* Messages Area */}
            <div ref={scrollRef} className="flex-1 overflow-y-auto p-4 space-y-6 scrollbar-hide bg-black/40">
              
              {/* Sticky Global Brief */}
              {globalSummary && (
                <div className="p-3 bg-forensic-accent/10 border border-forensic-accent/20 rounded-lg backdrop-blur-md">
                    <span className="text-[8px] font-mono text-forensic-accent uppercase mb-1 block">Dynamic Summary Update</span>
                    <p className="text-[10px] text-white/90 leading-relaxed italic">"{globalSummary}"</p>
                </div>
              )}

              {messages.length === 0 && !loading && (
                <div className="text-center py-12 space-y-4">
                  <Bot className="w-12 h-12 text-forensic-muted mx-auto opacity-20" />
                  <div className="space-y-1">
                    <p className="text-[10px] font-mono text-forensic-muted uppercase">Ready for grounding queries</p>
                    <p className="text-[9px] font-mono text-forensic-muted/50 uppercase">Ask about timelines, contradictions, or evidence rankings</p>
                  </div>
                </div>
              )}

              {messages.map((msg, i) => (
                <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div className={`max-w-[85%] p-3 rounded-xl text-xs leading-relaxed ${
                    msg.role === 'user' 
                      ? 'bg-forensic-accent/20 border border-forensic-accent/30 text-white' 
                      : 'bg-forensic-surface border border-forensic-border text-white/90'
                  }`}>
                    {msg.content}
                    
                    {msg.citations && msg.citations.length > 0 && (
                      <div className="mt-3 pt-3 border-t border-forensic-border/50 flex flex-wrap gap-1.5">
                        <span className="text-[8px] font-mono text-forensic-muted uppercase w-full mb-1">Sources Cited:</span>
                        {msg.citations.map((cite: any, j: number) => (
                          <div key={j} className="flex items-center px-1.5 py-0.5 rounded bg-black/40 border border-forensic-border text-[8px] font-mono text-forensic-accent">
                            <ShieldCheck className="w-2.5 h-2.5 mr-1" />
                            {cite.id.substring(0, 8)}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ))}
              
              {loading && (
                <div className="flex justify-start">
                  <div className="bg-forensic-surface border border-forensic-border p-4 rounded-xl flex items-center space-x-3">
                    <div className="flex space-x-1">
                      <div className="w-1.5 h-1.5 bg-forensic-accent rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                      <div className="w-1.5 h-1.5 bg-forensic-accent rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                      <div className="w-1.5 h-1.5 bg-forensic-accent rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                    </div>
                    <span className="text-[9px] font-mono text-forensic-muted uppercase">Querying Investigation Memory...</span>
                  </div>
                </div>
              )}
            </div>

            {/* Input Footer */}
            <div className="p-4 border-t border-forensic-border bg-black/60">
              <form onSubmit={handleQuery} className="relative">
                <input
                  type="text"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="EXAMINE EVIDENCE..."
                  className="w-full bg-forensic-bg border border-forensic-border rounded-lg pl-4 pr-12 py-3 text-xs font-mono placeholder:text-forensic-muted focus:outline-none focus:border-forensic-accent/50 transition-all"
                />
                <button
                  type="submit"
                  disabled={loading}
                  className="absolute right-2 top-1/2 -translate-y-1/2 p-2 text-forensic-muted hover:text-forensic-accent transition-colors disabled:opacity-50"
                >
                  <Send className="w-4 h-4" />
                </button>
              </form>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

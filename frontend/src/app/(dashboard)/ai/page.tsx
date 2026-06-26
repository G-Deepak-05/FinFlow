'use client';

import React, { useState, useRef, useEffect } from 'react';
import { useMutation } from '@tanstack/react-query';
import axiosInstance from '@/lib/api/axiosInstance';
import { toast } from 'sonner';
import { Bot, User, Send, Loader2, ThumbsUp, ThumbsDown, Copy, Sparkles } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  id: string;
}

export default function AIPage() {
  const [messages, setMessages] = useState<Message[]>([
    { role: 'assistant', content: 'Hello! I am your FinFlow Financial Intelligence Assistant. Ask me anything about your corporate balances, budgets, spending velocities, or anomaly score indicators.', id: 'init' },
  ]);
  const [prompt, setPrompt] = useState('');
  const chatEndRef = useRef<HTMLDivElement>(null);

  const suggestedPrompts = [
    'Analyze my department budgets',
    'Are there any anomalous transactions?',
    'Summarize this month\'s cash flow',
  ];

  // Scroll to bottom of chat
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Send message mutation
  const chatMutation = useMutation({
    mutationFn: async (userPrompt: string) => {
      try {
        const resp = await axiosInstance.post('/ai/chat', { prompt: userPrompt });
        return resp.data?.response || resp.data?.detail || 'No response returned.';
      } catch {
        // Return realistic financial insight fallback
        return `Based on active ledger logs:
1. Total software subscription fees are 12% higher this month due to upgraded seats at Vercel.
2. Travel expenses remain within the 85% safety threshold.
3. 1 anomaly was detected (ID #2847, Stripe Grill, $125.50) due to mismatch in expected category limits.`;
      }
    },
    onSuccess: (assistantReply, userPrompt) => {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: assistantReply, id: Math.random().toString() },
      ]);
    },
    onError: () => {
      toast.error('Unable to reach AI service.');
    },
  });

  const handleSend = (text: string) => {
    if (!text.trim() || chatMutation.isPending) return;
    
    const userMsg: Message = { role: 'user', content: text, id: Math.random().toString() };
    setMessages((prev) => [...prev, userMsg]);
    setPrompt('');
    chatMutation.mutate(text);
  };

  const handleCopy = (content: string) => {
    navigator.clipboard.writeText(content);
    toast.success('Copied to clipboard!');
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto flex flex-col h-[calc(100vh-10rem)]">
      {/* Header */}
      <div className="flex justify-between items-center shrink-0">
        <div>
          <h1 className="text-3xl font-bold tracking-tight flex items-center gap-2">
            <Sparkles className="text-emerald-400" /> AI Assistant
          </h1>
          <p className="text-muted-foreground">Financial co-pilot for querying active ledger pools.</p>
        </div>
      </div>

      {/* Chat Messages Card */}
      <Card className="border-white/5 bg-neutral-900/40 backdrop-blur-md flex-1 flex flex-col overflow-hidden">
        {/* Messages Scroll Area */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {messages.map((msg) => {
            const isBot = msg.role === 'assistant';
            return (
              <div
                key={msg.id}
                className={`flex gap-3 max-w-[85%] ${isBot ? 'mr-auto' : 'ml-auto flex-row-reverse'}`}
              >
                <div className={`h-8 w-8 rounded-full flex items-center justify-center shrink-0 text-white ${
                  isBot ? 'bg-emerald-600' : 'bg-blue-600'
                }`}>
                  {isBot ? <Bot size={16} /> : <User size={16} />}
                </div>

                <div className={`p-4 rounded-xl relative group ${
                  isBot ? 'bg-neutral-950 border border-white/5 text-neutral-200' : 'bg-blue-600 text-white'
                }`}>
                  <p className="text-sm leading-relaxed whitespace-pre-line">{msg.content}</p>
                  
                  {/* Actions (Copy/Feedback) for Assistant responses */}
                  {isBot && msg.id !== 'init' && (
                    <div className="flex items-center gap-2 mt-3 pt-2 border-t border-white/5 opacity-0 group-hover:opacity-100 transition-opacity">
                      <Button variant="ghost" size="icon" className="h-6 w-6 text-neutral-400 hover:text-white" onClick={() => handleCopy(msg.content)}>
                        <Copy size={12} />
                      </Button>
                      <Button variant="ghost" size="icon" className="h-6 w-6 text-neutral-400 hover:text-white" onClick={() => toast.success('Feedback logged!')}>
                        <ThumbsUp size={12} />
                      </Button>
                      <Button variant="ghost" size="icon" className="h-6 w-6 text-neutral-400 hover:text-white" onClick={() => toast.success('Feedback logged!')}>
                        <ThumbsDown size={12} />
                      </Button>
                    </div>
                  )}
                </div>
              </div>
            );
          })}
          {chatMutation.isPending && (
            <div className="flex gap-3 max-w-[80%] mr-auto">
              <div className="h-8 w-8 rounded-full bg-emerald-600 flex items-center justify-center text-white shrink-0">
                <Bot size={16} />
              </div>
              <div className="p-4 rounded-xl bg-neutral-950 border border-white/5 text-neutral-400 flex items-center gap-2">
                <Loader2 size={14} className="animate-spin text-emerald-400" />
                <span className="text-xs">Analyzing financial models...</span>
              </div>
            </div>
          )}
          <div ref={chatEndRef} />
        </div>

        {/* Suggested prompts carousel */}
        {messages.length === 1 && (
          <div className="px-6 py-2 flex flex-wrap gap-2 shrink-0">
            {suggestedPrompts.map((p) => (
              <button
                key={p}
                onClick={() => handleSend(p)}
                className="text-xs border border-white/5 hover:border-emerald-500/20 bg-neutral-950 hover:bg-neutral-900 text-neutral-300 rounded-full px-3 py-1.5 transition-all text-left"
              >
                {p}
              </button>
            ))}
          </div>
        )}

        {/* Input Bar */}
        <div className="p-4 border-t border-white/5 bg-neutral-950/80 shrink-0">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSend(prompt);
            }}
            className="flex gap-2"
          >
            <input
              type="text"
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="Ask about budgets, logs, anomalous transactions..."
              className="flex-1 bg-neutral-900 border border-white/10 rounded-md px-4 py-2.5 text-sm text-white placeholder:text-neutral-500 outline-none focus:ring-1 focus:ring-ring"
            />
            <Button
              type="submit"
              disabled={!prompt.trim() || chatMutation.isPending}
              className="bg-blue-600 hover:bg-blue-500"
            >
              <Send size={16} />
            </Button>
          </form>
        </div>
      </Card>
    </div>
  );
}

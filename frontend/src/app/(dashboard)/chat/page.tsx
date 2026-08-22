"use client";

import React, { useState } from "react";
import { MessageSquare, Send, Sparkles, Bot, User, BookOpen, Layers, Paperclip } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";

export default function ChatPage() {
  const [messages, setMessages] = useState<Array<{ id: string; role: string; content: string; citations: string[] }>>([
    {
      id: "1",
      role: "assistant",
      content: "Hello! I am the Bheem AI Assistant. Once the RAG pipeline is connected in Phase 6, I will provide grounded answers with citations over your uploaded datasets and document knowledge bases.",
      citations: [],
    },
  ]);
  const [inputQuery, setInputQuery] = useState("");

  const handleSendMessage = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputQuery.trim()) return;

    const userMsg = {
      id: Date.now().toString(),
      role: "user",
      content: inputQuery,
      citations: [],
    };

    const botMsg = {
      id: (Date.now() + 1).toString(),
      role: "assistant",
      content: `[Phase 6 Standby]: Received query "${inputQuery}". RAG context retrieval and LLM response generation will be active when FastAPI and Qdrant backend services are deployed.`,
      citations: ["HR_Policy_2026.pdf (Page 4)"],
    };

    setMessages([...messages, userMsg, botMsg]);
    setInputQuery("");
  };

  return (
    <div className="space-y-6 flex flex-col h-[calc(100vh-8rem)]">
      <PageHeader
        title="AI Copilot & Document RAG Chat"
        description="Ask questions over your datasets and knowledge bases with source citation grounding."
      >
        <Badge variant="outline" className="font-mono text-xs border-purple-800 text-purple-400">
          Phase 6 LLM Engine
        </Badge>
      </PageHeader>

      {/* Chat Messages Container */}
      <Card className="flex-1 flex flex-col min-h-0 overflow-hidden border-slate-200 dark:border-slate-800">
        <CardContent className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex gap-3 text-sm max-w-3xl ${
                msg.role === "user" ? "ml-auto flex-row-reverse" : ""
              }`}
            >
              <div
                className={`h-8 w-8 rounded-lg flex items-center justify-center shrink-0 ${
                  msg.role === "user"
                    ? "bg-indigo-600 text-white"
                    : "bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-700"
                }`}
              >
                {msg.role === "user" ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
              </div>

              <div className="space-y-1">
                <div
                  className={`p-3.5 rounded-xl text-sm leading-relaxed ${
                    msg.role === "user"
                      ? "bg-indigo-600 text-white rounded-tr-none"
                      : "bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-slate-800 dark:text-slate-200 rounded-tl-none"
                  }`}
                >
                  {msg.content}
                </div>

                {msg.citations && msg.citations.length > 0 && (
                  <div className="flex items-center gap-1.5 pt-1 text-[11px] font-mono text-slate-400">
                    <BookOpen className="h-3 w-3 text-purple-400" />
                    <span>Cited Sources:</span>
                    {msg.citations.map((c) => (
                      <span key={c} className="px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-400">
                        {c}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}
        </CardContent>

        {/* Input Bar */}
        <div className="p-4 border-t border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950">
          <form onSubmit={handleSendMessage} className="flex gap-2">
            <Input
              placeholder="Ask a question about your project, datasets, or uploaded documents..."
              value={inputQuery}
              onChange={(e) => setInputQuery(e.target.value)}
              className="flex-1"
            />
            <Button type="submit" size="md" className="gap-2">
              <Send className="h-4 w-4" />
              <span>Send</span>
            </Button>
          </form>
        </div>
      </Card>
    </div>
  );
}

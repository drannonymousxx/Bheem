"use client";

import React, { useState, useEffect, useRef } from "react";
import {
  MessageSquare,
  Send,
  Sparkles,
  Bot,
  User,
  BookOpen,
  Layers,
  Database,
  CheckCircle2,
  AlertCircle,
  Plus,
  ChevronRight,
  Code2,
  FileText,
  X,
  RefreshCw,
} from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import {
  fetchProjects,
  fetchConversations,
  createConversation,
  fetchMessages,
  askRag,
  fetchRagHealth,
  Project,
  Conversation,
  ChatMessage,
  Citation,
  RAGHealthResponse,
} from "@/lib/api";

export default function ChatPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<string>("");
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string>("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputQuery, setInputQuery] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(true);
  const [sending, setSending] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [ragHealth, setRagHealth] = useState<RAGHealthResponse | null>(null);

  // Inspector & Debug Drawers
  const [selectedCitation, setSelectedCitation] = useState<Citation | null>(null);
  const [debugSummary, setDebugSummary] = useState<Record<string, any> | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Scroll to bottom when messages update
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, sending]);

  // Load Projects & Health on Mount
  useEffect(() => {
    async function init() {
      try {
        setLoading(true);
        const [projectList] = await Promise.all([fetchProjects().catch(() => [])]);
        setProjects(projectList);

        if (projectList.length > 0) {
          const firstProjId = projectList[0].id;
          setSelectedProjectId(firstProjId);
          loadHealth(firstProjId);
          loadConversations(firstProjId);
        }
      } catch (err: any) {
        setError(err.message || "Failed to initialize RAG Chat");
      } finally {
        setLoading(false);
      }
    }
    init();
  }, []);

  // Fetch Health & Conversations when Project Changes
  useEffect(() => {
    if (!selectedProjectId) return;
    loadHealth(selectedProjectId);
    loadConversations(selectedProjectId);
  }, [selectedProjectId]);

  // Fetch Messages when Active Conversation Changes
  useEffect(() => {
    if (!activeConversationId || !selectedProjectId) return;
    loadMessages(activeConversationId, selectedProjectId);
  }, [activeConversationId]);

  async function loadHealth(projId: string) {
    try {
      const h = await fetchRagHealth(projId);
      setRagHealth(h);
    } catch {
      setRagHealth(null);
    }
  }

  async function loadConversations(projId: string) {
    try {
      const convs = await fetchConversations(projId);
      setConversations(convs);
      if (convs.length > 0) {
        setActiveConversationId(convs[0].id);
      } else {
        setActiveConversationId("");
        setMessages([]);
      }
    } catch {
      setConversations([]);
      setMessages([]);
    }
  }

  async function loadMessages(convId: string, projId: string) {
    try {
      const msgs = await fetchMessages(convId, projId);
      setMessages(msgs);
    } catch {
      setMessages([]);
    }
  }

  const handleNewConversation = async () => {
    if (!selectedProjectId) return;
    try {
      const newConv = await createConversation(selectedProjectId, "New RAG Chat");
      setConversations((prev) => [newConv, ...prev]);
      setActiveConversationId(newConv.id);
      setMessages([]);
    } catch (err: any) {
      alert(`Failed to create thread: ${err.message}`);
    }
  };

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputQuery.trim() || !selectedProjectId || sending) return;

    const queryText = inputQuery.trim();
    setInputQuery("");
    setError(null);
    setSending(true);

    // Optimistic User Message
    const tempUserMsg: ChatMessage = {
      conversation_id: activeConversationId || "temp",
      project_id: selectedProjectId,
      role: "user",
      content: queryText,
    };

    setMessages((prev) => [...prev, tempUserMsg]);

    try {
      const resp = await askRag(
        selectedProjectId,
        queryText,
        activeConversationId || undefined
      );

      if (!activeConversationId) {
        setActiveConversationId(resp.conversation_id);
        loadConversations(selectedProjectId);
      }

      setMessages((prev) => {
        // Replace temp message with server response
        const filtered = prev.filter((m) => m.role !== "user" || m.content !== queryText);
        return [...filtered, resp.user_message, resp.assistant_message];
      });

      setDebugSummary(resp.retrieval_summary);
    } catch (err: any) {
      setError(err.message || "Failed to generate grounded RAG answer");
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="space-y-6 flex flex-col h-[calc(100vh-8rem)]">
      <PageHeader
        title="RAG AI Copilot"
        description="Ask grounded questions over your project documents with source citations."
      >
        <div className="flex items-center gap-3">
          {projects.length > 0 && (
            <select
              value={selectedProjectId}
              onChange={(e) => setSelectedProjectId(e.target.value)}
              className="bg-slate-900 border border-slate-800 rounded-md px-3 py-1.5 text-sm text-slate-200 focus:outline-none focus:ring-2 focus:ring-purple-500"
            >
              {projects.map((p) => (
                <option key={p.id} value={p.id}>
                  Project: {p.name}
                </option>
              ))}
            </select>
          )}
          <Button
            size="sm"
            variant="outline"
            className="gap-2 border-slate-800 hover:bg-slate-800 text-slate-300"
            onClick={handleNewConversation}
            disabled={!selectedProjectId}
          >
            <Plus className="h-4 w-4" />
            <span>New Chat</span>
          </Button>
        </div>
      </PageHeader>

      {/* RAG Provider & Infrastructure Banner */}
      <Card className="bg-slate-900/40 border-slate-800">
        <CardContent className="p-3 flex flex-wrap items-center justify-between gap-4 text-xs font-mono">
          <div className="flex items-center gap-3">
            <Layers className="h-4 w-4 text-purple-400" />
            <span className="text-slate-300">
              Provider: <strong className="text-purple-400">{ragHealth?.llm_provider || "Ollama"}</strong> ({ragHealth?.llm_model || "llama3.2"})
            </span>
            <span className="text-slate-600">|</span>
            <span className="text-slate-400">Embedding: all-MiniLM-L6-v2 (384d)</span>
          </div>
          <div className="flex items-center gap-2">
            {ragHealth?.status === "healthy" ? (
              <Badge className="bg-emerald-500/10 text-emerald-400 border-emerald-500/30 gap-1.5">
                <CheckCircle2 className="h-3 w-3" /> Qdrant & LLM Ready
              </Badge>
            ) : (
              <Badge className="bg-amber-500/10 text-amber-400 border-amber-500/30 gap-1.5">
                <AlertCircle className="h-3 w-3" /> Search Standby / LLM Pending
              </Badge>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Main Chat Layout: Sidebar + Conversation Timeline */}
      <div className="flex-1 flex gap-4 min-h-0">
        {/* Conversation Threads Sidebar */}
        <Card className="w-64 hidden md:flex flex-col bg-slate-900/40 border-slate-800">
          <CardHeader className="p-3 border-b border-slate-800/80">
            <CardTitle className="text-xs font-mono text-slate-400 uppercase flex items-center justify-between">
              <span>Chat Threads</span>
              <Button size="icon" variant="ghost" className="h-6 w-6" onClick={handleNewConversation}>
                <Plus className="h-3.5 w-3.5" />
              </Button>
            </CardTitle>
          </CardHeader>
          <CardContent className="p-2 flex-1 overflow-y-auto space-y-1">
            {conversations.length === 0 ? (
              <div className="p-4 text-center text-xs text-slate-500 font-mono">No active threads</div>
            ) : (
              conversations.map((conv) => (
                <button
                  key={conv.id}
                  onClick={() => setActiveConversationId(conv.id)}
                  className={`w-full text-left p-2.5 rounded-lg text-xs font-medium transition-colors flex items-center justify-between ${
                    activeConversationId === conv.id
                      ? "bg-purple-600/20 text-purple-300 border border-purple-500/30"
                      : "text-slate-400 hover:bg-slate-800/40 hover:text-slate-200"
                  }`}
                >
                  <span className="truncate pr-2">{conv.title}</span>
                  <ChevronRight className="h-3.5 w-3.5 shrink-0 opacity-60" />
                </button>
              ))
            )}
          </CardContent>
        </Card>

        {/* Chat Timeline & Input */}
        <Card className="flex-1 flex flex-col min-h-0 overflow-hidden bg-slate-900/30 border-slate-800">
          {/* Error / Provider Guidance Banner */}
          {error && (
            <div className="p-3 bg-amber-500/10 border-b border-amber-500/20 text-xs text-amber-300 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <AlertCircle className="h-4 w-4 shrink-0 text-amber-400" />
                <span>{error}</span>
              </div>
              <Button size="sm" variant="ghost" className="h-6 text-amber-400 hover:bg-amber-500/20" onClick={() => loadHealth(selectedProjectId)}>
                <RefreshCw className="h-3 w-3 mr-1" /> Retry
              </Button>
            </div>
          )}

          {/* Messages List */}
          <CardContent className="flex-1 overflow-y-auto p-4 space-y-4">
            {messages.length === 0 ? (
              <div className="p-12 text-center space-y-3">
                <div className="p-3 bg-purple-500/10 rounded-full w-12 h-12 flex items-center justify-center mx-auto text-purple-400">
                  <Sparkles className="h-6 w-6" />
                </div>
                <div className="text-slate-200 font-medium">Ask Bheem RAG Copilot</div>
                <div className="text-xs text-slate-400 max-w-sm mx-auto">
                  Ask questions over uploaded PDF, DOCX, TXT, or Markdown files. Responses are strictly grounded with source citations.
                </div>
              </div>
            ) : (
              messages.map((msg, idx) => (
                <div
                  key={msg.id || idx}
                  className={`flex gap-3 text-sm max-w-3xl ${
                    msg.role === "user" ? "ml-auto flex-row-reverse" : ""
                  }`}
                >
                  <div
                    className={`h-8 w-8 rounded-lg flex items-center justify-center shrink-0 ${
                      msg.role === "user"
                        ? "bg-purple-600 text-white"
                        : "bg-slate-800 text-cyan-400 border border-slate-700"
                    }`}
                  >
                    {msg.role === "user" ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
                  </div>

                  <div className="space-y-2">
                    <div
                      className={`p-3.5 rounded-xl text-sm leading-relaxed ${
                        msg.role === "user"
                          ? "bg-purple-600 text-white rounded-tr-none"
                          : "bg-slate-900/90 border border-slate-800 text-slate-200 rounded-tl-none"
                      }`}
                    >
                      <div className="whitespace-pre-wrap">{msg.content}</div>
                    </div>

                    {/* Citations Footer */}
                    {msg.citations && msg.citations.length > 0 && (
                      <div className="flex flex-wrap items-center gap-1.5 pt-1 text-[11px] font-mono">
                        <BookOpen className="h-3.5 w-3.5 text-purple-400 mr-1" />
                        <span className="text-slate-400">Citations:</span>
                        {msg.citations.map((c) => (
                          <button
                            key={c.citation_index}
                            onClick={() => setSelectedCitation(c)}
                            className="px-2 py-0.5 rounded bg-purple-500/10 hover:bg-purple-500/20 text-purple-300 border border-purple-500/30 transition-colors flex items-center gap-1 cursor-pointer"
                          >
                            <span>[{c.citation_index}]</span>
                            <span className="truncate max-w-[120px]">{c.document_name}</span>
                            {c.page_number && <span className="text-purple-400/80">P.{c.page_number}</span>}
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ))
            )}

            {sending && (
              <div className="flex gap-3 text-sm max-w-3xl">
                <div className="h-8 w-8 rounded-lg bg-slate-800 text-cyan-400 border border-slate-700 flex items-center justify-center shrink-0">
                  <Bot className="h-4 w-4 animate-pulse" />
                </div>
                <div className="p-3.5 rounded-xl bg-slate-900/90 border border-slate-800 text-slate-400 text-xs font-mono flex items-center gap-2">
                  <RefreshCw className="h-3.5 w-3.5 animate-spin text-purple-400" />
                  <span>Executing Hybrid RRF Retrieval & Grounded Generation...</span>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </CardContent>

          {/* Developer Debug Drawer (Optional Expansion) */}
          {debugSummary && (
            <div className="p-2.5 bg-slate-950 border-t border-slate-800 text-[11px] font-mono text-slate-400 flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-3">
                <Code2 className="h-3.5 w-3.5 text-purple-400" />
                <span>Dense: {debugSummary.dense_count}</span>
                <span>|</span>
                <span>Sparse (BM25): {debugSummary.sparse_count}</span>
                <span>|</span>
                <span>RRF Fused: {debugSummary.fused_count}</span>
                <span>|</span>
                <span>Context Chunks: {debugSummary.context_count}</span>
              </div>
              <Badge variant="outline" className="text-[10px] border-slate-800 text-slate-400 font-mono">
                {debugSummary.is_sufficient ? "Grounded Answer" : "Insufficient Context"}
              </Badge>
            </div>
          )}

          {/* Input Bar */}
          <div className="p-4 border-t border-slate-800 bg-slate-950/60">
            <form onSubmit={handleSendMessage} className="flex gap-2">
              <Input
                placeholder="Ask a question about your project documents..."
                value={inputQuery}
                onChange={(e) => setInputQuery(e.target.value)}
                className="flex-1 bg-slate-900 border-slate-800 text-slate-200"
                disabled={sending || !selectedProjectId}
              />
              <Button
                type="submit"
                className="bg-purple-600 hover:bg-purple-500 text-white gap-2"
                disabled={sending || !inputQuery.trim() || !selectedProjectId}
              >
                <Send className="h-4 w-4" />
                <span>Send</span>
              </Button>
            </form>
          </div>
        </Card>
      </div>

      {/* Citation Preview Modal/Drawer */}
      {selectedCitation && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <Card className="w-full max-w-lg bg-slate-900 border-slate-800 shadow-2xl">
            <CardHeader className="flex flex-row items-center justify-between pb-3 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <FileText className="h-4 w-4 text-purple-400" />
                <CardTitle className="text-sm font-mono text-slate-200">
                  Citation [{selectedCitation.citation_index}]: {selectedCitation.document_name}
                </CardTitle>
              </div>
              <Button size="icon" variant="ghost" className="h-6 w-6 text-slate-400" onClick={() => setSelectedCitation(null)}>
                <X className="h-4 w-4" />
              </Button>
            </CardHeader>
            <CardContent className="p-4 space-y-3 text-xs">
              <div className="flex flex-wrap items-center gap-4 text-slate-400 font-mono">
                {selectedCitation.page_number && <span>Page: {selectedCitation.page_number}</span>}
                {selectedCitation.section && <span className="text-purple-300">Section: {selectedCitation.section}</span>}
                <span className="text-slate-600">Chunk ID: {selectedCitation.chunk_id}</span>
              </div>
              <div className="p-3 bg-slate-950 rounded border border-slate-800 text-slate-300 font-sans leading-relaxed whitespace-pre-wrap">
                {selectedCitation.quoted_text}
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}

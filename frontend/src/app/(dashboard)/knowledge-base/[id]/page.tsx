"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  ArrowLeft,
  FileText,
  Layers,
  Search,
  Cpu,
  Database,
  CheckCircle2,
  AlertCircle,
  FileCheck,
} from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { fetchDocument, fetchDocumentChunks, KBDocument, DocumentChunk } from "@/lib/api";

export default function DocumentChunkInspectorPage() {
  const [docId, setDocId] = useState<string>("");
  const [document, setDocument] = useState<KBDocument | null>(null);
  const [chunks, setChunks] = useState<DocumentChunk[]>([]);
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // Extract ID from pathname window location if params unavailable
    const pathParts = window.location.pathname.split("/");
    const idFromPath = pathParts[pathParts.length - 1];
    if (idFromPath && idFromPath !== "[id]") {
      setDocId(idFromPath);
    }
  }, []);

  useEffect(() => {
    if (!docId) return;

    async function loadData() {
      try {
        setLoading(true);
        setError(null);
        const [docData, chunkList] = await Promise.all([
          fetchDocument(docId),
          fetchDocumentChunks(docId).catch(() => []),
        ]);
        setDocument(docData);
        setChunks(chunkList);
      } catch (err: any) {
        setError(err.message || "Failed to load document chunk details");
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, [docId]);

  const filteredChunks = chunks.filter((c) => {
    if (!searchQuery.trim()) return true;
    const q = searchQuery.toLowerCase();
    return (
      c.text.toLowerCase().includes(q) ||
      (c.section && c.section.toLowerCase().includes(q)) ||
      c.chunk_index.toString() === q
    );
  });

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <Link href="/knowledge-base">
          <Button size="sm" variant="ghost" className="gap-2 text-slate-400 hover:text-slate-200">
            <ArrowLeft className="h-4 w-4" />
            <span>Back to Knowledge Base</span>
          </Button>
        </Link>
      </div>

      {loading ? (
        <div className="p-12 text-center text-slate-400 text-sm animate-pulse">
          Loading document chunk details...
        </div>
      ) : error || !document ? (
        <div className="p-6 bg-red-500/10 border border-red-500/20 rounded-lg text-sm text-red-400 flex items-center gap-3">
          <AlertCircle className="h-5 w-5" />
          <span>{error || "Document not found."}</span>
        </div>
      ) : (
        <>
          <PageHeader
            title={document.name}
            description={`Original file: ${document.original_filename} (${formatFileSize(document.file_size)})`}
          >
            <Badge className="bg-emerald-500/10 text-emerald-400 border-emerald-500/30 gap-1.5 py-1 px-3">
              <CheckCircle2 className="h-3.5 w-3.5" /> Vector Indexed
            </Badge>
          </PageHeader>

          {/* Document Stats Overview */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <Card className="bg-slate-900/40 border-slate-800">
              <CardContent className="p-4 flex items-center gap-3">
                <div className="p-2.5 bg-blue-500/10 rounded-lg text-blue-400">
                  <FileText className="h-5 w-5" />
                </div>
                <div>
                  <div className="text-xs text-slate-400">Pages / Words</div>
                  <div className="text-base font-semibold text-slate-100 font-mono">
                    {document.page_count} pages / {document.word_count.toLocaleString()} words
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="bg-slate-900/40 border-slate-800">
              <CardContent className="p-4 flex items-center gap-3">
                <div className="p-2.5 bg-purple-500/10 rounded-lg text-purple-400">
                  <Layers className="h-5 w-5" />
                </div>
                <div>
                  <div className="text-xs text-slate-400">Generated Chunks</div>
                  <div className="text-base font-semibold text-slate-100 font-mono">
                    {document.chunk_count} chunks
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="bg-slate-900/40 border-slate-800">
              <CardContent className="p-4 flex items-center gap-3">
                <div className="p-2.5 bg-cyan-500/10 rounded-lg text-cyan-400">
                  <Cpu className="h-5 w-5" />
                </div>
                <div>
                  <div className="text-xs text-slate-400">Embedding Model</div>
                  <div className="text-sm font-semibold text-slate-100 font-mono truncate max-w-[140px]" title={document.embedding_model}>
                    {document.embedding_model || "all-MiniLM-L6-v2"}
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="bg-slate-900/40 border-slate-800">
              <CardContent className="p-4 flex items-center gap-3">
                <div className="p-2.5 bg-emerald-500/10 rounded-lg text-emerald-400">
                  <Database className="h-5 w-5" />
                </div>
                <div>
                  <div className="text-xs text-slate-400">Vector Dimensions</div>
                  <div className="text-base font-semibold text-slate-100 font-mono">
                    {document.embedding_dimension || 384}d (Cosine)
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Chunk Inspector Header & Filter */}
          <Card className="bg-slate-900/30 border-slate-800">
            <CardHeader className="flex flex-row items-center justify-between gap-4 pb-4">
              <div>
                <CardTitle className="text-base text-slate-100 flex items-center gap-2">
                  <FileCheck className="h-5 w-5 text-cyan-400" />
                  Deterministic Chunk Inspector ({chunks.length})
                </CardTitle>
                <CardDescription className="text-xs text-slate-400">
                  Inspect exact text segments, character offsets, section headings, and page boundaries.
                </CardDescription>
              </div>
              <div className="w-full max-w-xs relative">
                <Search className="h-4 w-4 absolute left-3 top-2.5 text-slate-500" />
                <Input
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search chunk text or section..."
                  className="bg-slate-950 border-slate-800 pl-9 text-xs text-slate-200"
                />
              </div>
            </CardHeader>

            <CardContent className="space-y-4">
              {filteredChunks.length === 0 ? (
                <div className="p-8 text-center text-slate-400 text-sm">
                  {searchQuery ? "No chunks match your search query." : "No chunks available for inspection."}
                </div>
              ) : (
                filteredChunks.map((chunk) => (
                  <div
                    key={chunk.chunk_id}
                    className="p-4 bg-slate-950/60 border border-slate-800 rounded-lg space-y-2 hover:border-slate-700 transition-colors"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2 text-xs font-mono">
                      <div className="flex items-center gap-2">
                        <Badge className="bg-cyan-500/10 text-cyan-400 border-cyan-500/30 font-mono">
                          Chunk #{chunk.chunk_index}
                        </Badge>
                        {chunk.page_number && (
                          <span className="text-slate-400">Page {chunk.page_number}</span>
                        )}
                        {chunk.section && (
                          <span className="text-purple-400 font-sans font-medium">
                            Section: {chunk.section}
                          </span>
                        )}
                      </div>
                      <div className="text-slate-500">
                        Chars {chunk.character_start} - {chunk.character_end} ({chunk.text.length} chars)
                      </div>
                    </div>
                    <div className="p-3 bg-slate-900/80 rounded border border-slate-800/80 text-xs text-slate-300 font-sans leading-relaxed whitespace-pre-wrap">
                      {chunk.text}
                    </div>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
}

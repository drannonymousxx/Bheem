"use client";

import React from "react";
import { BookOpen, Plus, FileText, Layers, Search, Cpu } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { EmptyState } from "@/components/shared/empty-state";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export default function KnowledgeBasePage() {
  return (
    <div className="space-y-6">
      <PageHeader
        title="RAG Knowledge Base Hub"
        description="Build searchable knowledge from your documents (PDF, Markdown, TXT)."
      >
        <Button size="sm" className="gap-2">
          <Plus className="h-4 w-4" />
          <span>New Knowledge Base</span>
        </Button>
      </PageHeader>

      {/* RAG Vector Architecture Banner */}
      <Card className="bg-slate-900/40 border-slate-800">
        <CardContent className="p-4 flex flex-wrap items-center justify-between gap-4 text-xs font-mono text-slate-400">
          <div className="flex items-center gap-2">
            <Layers className="h-4 w-4 text-purple-400" />
            <span>Hybrid Pipeline: BM25 Sparse + Qdrant Vector Indexing + Cross-Encoder Rerank</span>
          </div>
          <Badge variant="outline" className="border-purple-800 text-purple-400">
            Phase 5 RAG
          </Badge>
        </CardContent>
      </Card>

      {/* Empty State */}
      <EmptyState
        icon={BookOpen}
        title="No Knowledge Bases Created"
        description="Build searchable knowledge from your documents. Chunk PDF and text files, compute vector embeddings, and store them in Qdrant."
        phaseBadge="Phase 5 RAG Engine"
        action={
          <Button size="sm" className="gap-2">
            <Plus className="h-4 w-4" />
            <span>Create Knowledge Corpus</span>
          </Button>
        }
      />
    </div>
  );
}

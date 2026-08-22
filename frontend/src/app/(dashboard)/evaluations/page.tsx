"use client";

import React from "react";
import { CheckCircle2, Play, LineChart, ShieldCheck, Target, Layers } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { MetricCard } from "@/components/shared/metric-card";
import { EmptyState } from "@/components/shared/empty-state";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export default function EvaluationsPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        title="RAG Quality & Retrieval Evaluation Dashboard"
        description="Measure retrieval and RAG quality (Faithfulness, Answer Relevance, Context Precision & Recall)."
      >
        <Button size="sm" className="gap-2">
          <Play className="h-4 w-4" />
          <span>Run Evaluation Benchmark</span>
        </Button>
      </PageHeader>

      {/* Target Metrics Overview */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Faithfulness"
          value="-- %"
          subtitle="Detect hallucination vs context"
          icon={ShieldCheck}
          badgeText="Phase 6"
          isPlaceholder={true}
        />
        <MetricCard
          title="Answer Relevance"
          value="-- %"
          subtitle="Query alignment metric"
          icon={Target}
          badgeText="Phase 6"
          isPlaceholder={true}
        />
        <MetricCard
          title="Context Precision"
          value="-- %"
          subtitle="Chunk ranking accuracy"
          icon={LineChart}
          badgeText="Phase 6"
          isPlaceholder={true}
        />
        <MetricCard
          title="Context Recall"
          value="-- %"
          subtitle="Ground truth retrieval rate"
          icon={CheckCircle2}
          badgeText="Phase 6"
          isPlaceholder={true}
        />
      </div>

      {/* Empty State */}
      <EmptyState
        icon={CheckCircle2}
        title="No Evaluations Executed Yet"
        description="Measure retrieval and RAG quality. Automated evaluation test suites will grade faithfulness, relevance, context precision, and context recall."
        phaseBadge="Phase 6 Benchmark"
        action={
          <Button size="sm" className="gap-2">
            <Play className="h-4 w-4" />
            <span>Configure Benchmark Suite</span>
          </Button>
        }
      />
    </div>
  );
}

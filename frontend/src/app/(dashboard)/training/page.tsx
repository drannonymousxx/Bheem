"use client";

import React from "react";
import { Activity, Play, Terminal, Clock, CheckCircle2, AlertCircle } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { MetricCard } from "@/components/shared/metric-card";
import { EmptyState } from "@/components/shared/empty-state";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export default function TrainingPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        title="Training Job Queue & Execution Monitor"
        description="Monitor model training jobs, background worker status, and streaming logs."
      >
        <Badge variant="outline" className="font-mono text-xs border-indigo-800 text-indigo-400">
          Phase 4 Background Execution
        </Badge>
      </PageHeader>

      {/* Queue Status Overview */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Running Jobs"
          value={0}
          subtitle="Active worker threads"
          icon={Activity}
          badgeText="Phase 4"
          isPlaceholder={true}
        />
        <MetricCard
          title="Queued Jobs"
          value={0}
          subtitle="Waiting in queue"
          icon={Clock}
          badgeText="Phase 4"
          isPlaceholder={true}
        />
        <MetricCard
          title="Completed Jobs"
          value={0}
          subtitle="Finished training runs"
          icon={CheckCircle2}
          badgeText="Phase 4"
          isPlaceholder={true}
        />
        <MetricCard
          title="Failed Jobs"
          value={0}
          subtitle="Execution errors"
          icon={AlertCircle}
          badgeText="Phase 4"
          isPlaceholder={true}
        />
      </div>

      {/* Empty State */}
      <EmptyState
        icon={Activity}
        title="No Training Jobs Executing"
        description="Monitor model training jobs. When you launch model training from the Experiments hub, background worker status and log streams will appear here."
        phaseBadge="Phase 4 Execution"
      />
    </div>
  );
}

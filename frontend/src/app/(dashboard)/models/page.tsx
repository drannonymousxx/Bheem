"use client";

import React from "react";
import { Box, Plus, Cpu, Layers, Download, CheckCircle } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { EmptyState } from "@/components/shared/empty-state";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export default function ModelsPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        title="Model Registry & Deployments"
        description="Manage trained and deployed models (Pickle binaries, XGBoost JSONs, PyTorch weights)."
      >
        <Badge variant="outline" className="font-mono text-xs border-indigo-800 text-indigo-400">
          Phase 4 ML Registry
        </Badge>
      </PageHeader>

      {/* Empty State */}
      <EmptyState
        icon={Box}
        title="No Saved Models in Registry"
        description="Manage trained and deployed models. Successful experiment runs will publish versioned artifacts into the registry for inference and API export."
        phaseBadge="Phase 4 Registry"
      />
    </div>
  );
}

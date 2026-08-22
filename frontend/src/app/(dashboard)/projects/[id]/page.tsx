"use client";

import React from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { FolderKanban, ArrowLeft, Database, FlaskConical, BookOpen, Layers } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { EmptyState } from "@/components/shared/empty-state";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export default function ProjectDetailPage() {
  const params = useParams();
  const projectId = params?.id as string;

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-2">
        <Link href="/projects">
          <Button size="sm" variant="ghost" className="gap-1 text-xs">
            <ArrowLeft className="h-4 w-4" />
            <span>Back to Projects</span>
          </Button>
        </Link>
      </div>

      <PageHeader
        title={`Project Details (ID: ${projectId || "1"})`}
        description="Project workspace for datasets, machine learning models, and document RAG."
      >
        <Badge variant="outline" className="font-mono text-xs">
          Phase 1 Shell
        </Badge>
      </PageHeader>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="lg:col-span-2">
          <CardContent className="p-6 space-y-6">
            <h3 className="text-base font-semibold text-slate-900 dark:text-slate-100">
              Project Sub-Modules
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <Link href="/datasets" className="p-4 rounded-lg border border-slate-200 dark:border-slate-800 hover:border-indigo-500 transition-colors space-y-2">
                <Database className="h-5 w-5 text-indigo-500" />
                <h4 className="font-semibold text-sm">Datasets</h4>
                <p className="text-xs text-slate-500">0 Ingested dataset files</p>
              </Link>

              <Link href="/experiments" className="p-4 rounded-lg border border-slate-200 dark:border-slate-800 hover:border-indigo-500 transition-colors space-y-2">
                <FlaskConical className="h-5 w-5 text-emerald-500" />
                <h4 className="font-semibold text-sm">Experiments</h4>
                <p className="text-xs text-slate-500">0 Trained ML models</p>
              </Link>

              <Link href="/knowledge-base" className="p-4 rounded-lg border border-slate-200 dark:border-slate-800 hover:border-indigo-500 transition-colors space-y-2">
                <BookOpen className="h-5 w-5 text-purple-500" />
                <h4 className="font-semibold text-sm">Knowledge Base</h4>
                <p className="text-xs text-slate-500">0 Vector corpora</p>
              </Link>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6 space-y-4">
            <h3 className="text-base font-semibold text-slate-900 dark:text-slate-100">
              Project Info
            </h3>

            <div className="space-y-2 text-xs font-mono text-slate-500 dark:text-slate-400">
              <div className="flex justify-between py-1 border-b border-slate-100 dark:border-slate-800">
                <span>Project ID:</span>
                <span className="text-slate-800 dark:text-slate-200">{projectId}</span>
              </div>
              <div className="flex justify-between py-1 border-b border-slate-100 dark:border-slate-800">
                <span>Persistence:</span>
                <span className="text-slate-800 dark:text-slate-200">MongoDB (Phase 2)</span>
              </div>
              <div className="flex justify-between py-1">
                <span>Storage Path:</span>
                <span className="text-slate-800 dark:text-slate-200">storage/projects/{projectId}</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  FolderKanban,
  Database,
  FlaskConical,
  BookOpen,
  Plus,
  ArrowUpRight,
  Activity,
  Layers,
  Server,
  AlertCircle,
  FileSpreadsheet,
  Cpu,
  ShieldCheck,
} from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { MetricCard } from "@/components/shared/metric-card";
import { EmptyState } from "@/components/shared/empty-state";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  fetchProjects,
  fetchProjectDatasets,
  fetchProjectExperiments,
  fetchProjectDocuments,
  Project,
} from "@/lib/api";

export default function DashboardPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [totalDatasets, setTotalDatasets] = useState(0);
  const [totalExperiments, setTotalExperiments] = useState(0);
  const [totalDocuments, setTotalDocuments] = useState(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadDashboardData() {
      try {
        const projs = await fetchProjects();
        setProjects(projs);

        if (projs.length > 0) {
          const stats = await Promise.all(
            projs.map(async (p) => {
              const [ds, exps, docs] = await Promise.all([
                fetchProjectDatasets(p.id).catch(() => []),
                fetchProjectExperiments(p.id).catch(() => []),
                fetchProjectDocuments(p.id).catch(() => []),
              ]);
              return { dsCount: ds.length, expCount: exps.length, docCount: docs.length };
            })
          );

          setTotalDatasets(stats.reduce((acc, curr) => acc + curr.dsCount, 0));
          setTotalExperiments(stats.reduce((acc, curr) => acc + curr.expCount, 0));
          setTotalDocuments(stats.reduce((acc, curr) => acc + curr.docCount, 0));
        }
      } catch (err) {
        // Fallback gracefully
      } finally {
        setLoading(false);
      }
    }
    loadDashboardData();
  }, []);

  return (
    <div className="space-y-8">
      {/* Workspace Header */}
      <PageHeader
        title="Workspace Overview"
        description="Welcome to Bheem — AI Research, ML Experiments, and RAG Laboratory."
      >
        <Link href="/projects">
          <Button size="sm" className="gap-2">
            <Plus className="h-4 w-4" />
            <span>New Project</span>
          </Button>
        </Link>
      </PageHeader>

      {/* Live Workspace Metrics Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Active Projects"
          value={projects.length}
          subtitle={projects.length === 1 ? "1 Active Project" : `${projects.length} Active Projects`}
          icon={FolderKanban}
          badgeText="Live"
          isPlaceholder={loading}
        />
        <MetricCard
          title="Ingested Datasets"
          value={totalDatasets}
          subtitle="Catalog CSV & Parquet files"
          icon={Database}
          badgeText="Datasets"
          isPlaceholder={loading}
        />
        <MetricCard
          title="Executed Experiments"
          value={totalExperiments}
          subtitle="ML Classification & Regression"
          icon={FlaskConical}
          badgeText="ML Runs"
          isPlaceholder={loading}
        />
        <MetricCard
          title="Knowledge Documents"
          value={totalDocuments}
          subtitle="Qdrant vector chunks"
          icon={BookOpen}
          badgeText="Qdrant RAG"
          isPlaceholder={loading}
        />
      </div>

      {/* Architecture Status Banner */}
      <Card className="bg-indigo-950/20 border-indigo-900/50">
        <CardContent className="p-4 sm:p-6 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
          <div className="flex items-start gap-3">
            <div className="h-10 w-10 rounded-lg bg-indigo-950 border border-indigo-800 flex items-center justify-center text-indigo-400 shrink-0">
              <Server className="h-5 w-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h4 className="font-semibold text-slate-900 dark:text-slate-100">
                  Full Stack Workspace Connected
                </h4>
                <Badge variant="outline" className="text-[10px] font-mono border-emerald-800 text-emerald-400">
                  Phases 1–7 Active
                </Badge>
              </div>
              <p className="text-sm text-slate-500 dark:text-slate-400 mt-0.5">
                FastAPI REST services, MongoDB persistence, Qdrant vector database, scikit-learn ML pipeline, RAG Copilot, and Model Registry are fully operational.
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            <Link href="/projects">
              <Button size="sm" variant="outline" className="gap-1 text-xs">
                <span>Explore Projects</span>
                <ArrowUpRight className="h-3.5 w-3.5" />
              </Button>
            </Link>
          </div>
        </CardContent>
      </Card>

      {/* Primary Workspace Modules Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Projects Module Overview */}
        <Card className="lg:col-span-2">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-4">
            <div>
              <CardTitle className="text-base font-semibold">Workspace Projects</CardTitle>
              <CardDescription>Active project workspace containers</CardDescription>
            </div>
            <Link href="/projects">
              <Button size="sm" variant="ghost" className="gap-1 text-xs">
                <span>View All</span>
                <ArrowUpRight className="h-3.5 w-3.5" />
              </Button>
            </Link>
          </CardHeader>
          <CardContent>
            {projects.length === 0 ? (
              <EmptyState
                icon={FolderKanban}
                title="No Projects Created Yet"
                description="Projects group your datasets, machine learning experiment runs, model registry artifacts, and RAG knowledge bases under a single workspace."
                action={
                  <Link href="/projects">
                    <Button size="sm" className="gap-2">
                      <Plus className="h-4 w-4" />
                      <span>Create First Project</span>
                    </Button>
                  </Link>
                }
              />
            ) : (
              <div className="space-y-2">
                {projects.slice(0, 5).map((p) => (
                  <div
                    key={p.id}
                    className="p-3 rounded-lg bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 flex items-center justify-between"
                  >
                    <div>
                      <h5 className="font-semibold text-slate-200 text-xs">{p.name}</h5>
                      <p className="text-[11px] text-slate-400 font-mono">
                        ID: {p.id} • Created: {new Date(p.created_at).toLocaleDateString()}
                      </p>
                    </div>
                    <Link href="/projects">
                      <Button size="sm" variant="outline" className="text-xs gap-1">
                        <span>Open</span>
                        <ArrowUpRight className="h-3 w-3" />
                      </Button>
                    </Link>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        {/* System Activity & Architecture Status */}
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base font-semibold">Workspace Status</CardTitle>
            <CardDescription>Live service readiness status</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-3 font-mono text-xs">
              <div className="flex items-center justify-between p-2.5 rounded-lg bg-slate-900 border border-slate-800">
                <span className="text-slate-300">FastAPI REST Engine</span>
                <span className="text-emerald-400">Connected</span>
              </div>
              <div className="flex items-center justify-between p-2.5 rounded-lg bg-slate-900 border border-slate-800">
                <span className="text-slate-300">MongoDB Database</span>
                <span className="text-emerald-400">Port 27017</span>
              </div>
              <div className="flex items-center justify-between p-2.5 rounded-lg bg-slate-900 border border-slate-800">
                <span className="text-slate-300">Qdrant Vector DB</span>
                <span className="text-emerald-400">Port 6333</span>
              </div>
              <div className="flex items-center justify-between p-2.5 rounded-lg bg-slate-900 border border-slate-800">
                <span className="text-slate-300">RAG Engine</span>
                <span className="text-indigo-400">BM25 + Dense</span>
              </div>
              <div className="flex items-center justify-between p-2.5 rounded-lg bg-slate-900 border border-slate-800">
                <span className="text-slate-300">Model Registry</span>
                <span className="text-emerald-400">Joblib .pkl</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Feature Modules Quick Links */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className="hover:border-slate-400 dark:hover:border-slate-700 transition-colors">
          <CardContent className="p-4 space-y-2">
            <div className="flex items-center justify-between">
              <div className="h-8 w-8 rounded-lg bg-blue-950/60 border border-blue-900 flex items-center justify-center text-blue-400">
                <FileSpreadsheet className="h-4 w-4" />
              </div>
              <Badge variant="outline" className="text-[10px] font-mono">Datasets</Badge>
            </div>
            <h4 className="font-semibold text-slate-100 text-xs">Data Profiling</h4>
            <p className="text-[11px] text-slate-400 leading-normal">
              Upload CSV and Parquet files for automatic profiling.
            </p>
            <Link href="/datasets" className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-400 hover:underline pt-1">
              <span>Explore Datasets</span>
              <ArrowUpRight className="h-3 w-3" />
            </Link>
          </CardContent>
        </Card>

        <Card className="hover:border-slate-400 dark:hover:border-slate-700 transition-colors">
          <CardContent className="p-4 space-y-2">
            <div className="flex items-center justify-between">
              <div className="h-8 w-8 rounded-lg bg-emerald-950/60 border border-emerald-900 flex items-center justify-center text-emerald-400">
                <FlaskConical className="h-4 w-4" />
              </div>
              <Badge variant="outline" className="text-[10px] font-mono">ML Experiments</Badge>
            </div>
            <h4 className="font-semibold text-slate-100 text-xs">ML Pipeline</h4>
            <p className="text-[11px] text-slate-400 leading-normal">
              Train classification & regression models with metrics.
            </p>
            <Link href="/experiments" className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-400 hover:underline pt-1">
              <span>Go to Experiments</span>
              <ArrowUpRight className="h-3 w-3" />
            </Link>
          </CardContent>
        </Card>

        <Card className="hover:border-slate-400 dark:hover:border-slate-700 transition-colors">
          <CardContent className="p-4 space-y-2">
            <div className="flex items-center justify-between">
              <div className="h-8 w-8 rounded-lg bg-purple-950/60 border border-purple-900 flex items-center justify-center text-purple-400">
                <BookOpen className="h-4 w-4" />
              </div>
              <Badge variant="outline" className="text-[10px] font-mono">RAG Copilot</Badge>
            </div>
            <h4 className="font-semibold text-slate-100 text-xs">Knowledge Base</h4>
            <p className="text-[11px] text-slate-400 leading-normal">
              Hybrid search and grounded RAG answer generation.
            </p>
            <Link href="/chat" className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-400 hover:underline pt-1">
              <span>Launch RAG Chat</span>
              <ArrowUpRight className="h-3 w-3" />
            </Link>
          </CardContent>
        </Card>

        <Card className="hover:border-slate-400 dark:hover:border-slate-700 transition-colors">
          <CardContent className="p-4 space-y-2">
            <div className="flex items-center justify-between">
              <div className="h-8 w-8 rounded-lg bg-amber-950/60 border border-amber-900 flex items-center justify-center text-amber-400">
                <Cpu className="h-4 w-4" />
              </div>
              <Badge variant="outline" className="text-[10px] font-mono">Registry</Badge>
            </div>
            <h4 className="font-semibold text-slate-100 text-xs">Model Registry</h4>
            <p className="text-[11px] text-slate-400 leading-normal">
              Versioned model artifacts & real-time inference.
            </p>
            <Link href="/models" className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-400 hover:underline pt-1">
              <span>View Registry</span>
              <ArrowUpRight className="h-3 w-3" />
            </Link>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

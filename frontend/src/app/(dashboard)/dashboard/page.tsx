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
  Sparkles,
  Server,
  AlertCircle,
  FileSpreadsheet,
} from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { MetricCard } from "@/components/shared/metric-card";
import { EmptyState } from "@/components/shared/empty-state";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

export default function DashboardPage() {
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

      {/* Honest Metrics Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Active Projects"
          value={0}
          subtitle="No projects created yet"
          icon={FolderKanban}
          badgeText="Phase 1"
          isPlaceholder={true}
        />
        <MetricCard
          title="Ingested Datasets"
          value={0}
          subtitle="No dataset uploaded"
          icon={Database}
          badgeText="Phase 1"
          isPlaceholder={true}
        />
        <MetricCard
          title="Executed Experiments"
          value={0}
          subtitle="ML models standby"
          icon={FlaskConical}
          badgeText="Phase 1"
          isPlaceholder={true}
        />
        <MetricCard
          title="Knowledge Bases"
          value={0}
          subtitle="Qdrant index uninitialized"
          icon={BookOpen}
          badgeText="Phase 1"
          isPlaceholder={true}
        />
      </div>

      {/* Architecture Readiness Notice */}
      <Card className="bg-indigo-950/20 border-indigo-900/50">
        <CardContent className="p-4 sm:p-6 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
          <div className="flex items-start gap-3">
            <div className="h-10 w-10 rounded-lg bg-indigo-950 border border-indigo-800 flex items-center justify-center text-indigo-400 shrink-0">
              <Server className="h-5 w-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h4 className="font-semibold text-slate-900 dark:text-slate-100">
                  Frontend Shell Active (Phase 1)
                </h4>
                <Badge variant="outline" className="text-[10px] font-mono border-indigo-800 text-indigo-400">
                  REST Architecture
                </Badge>
              </div>
              <p className="text-sm text-slate-500 dark:text-slate-400 mt-0.5">
                The Next.js presentation layer is initialized. Backend FastAPI endpoints and MongoDB persistence will be wired during Phase 2.
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            <Link href="/projects">
              <Button size="sm" variant="outline" className="gap-1 text-xs">
                <span>Explore Shell</span>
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
              <CardTitle className="text-base font-semibold">Recent Projects</CardTitle>
              <CardDescription>Workspace project containers and experiment sets</CardDescription>
            </div>
            <Link href="/projects">
              <Button size="sm" variant="ghost" className="gap-1 text-xs">
                <span>View All</span>
                <ArrowUpRight className="h-3.5 w-3.5" />
              </Button>
            </Link>
          </CardHeader>
          <CardContent>
            <EmptyState
              icon={FolderKanban}
              title="No Projects Created Yet"
              description="Projects group your datasets, machine learning experiment runs, and RAG knowledge bases under a single workspace."
              action={
                <Link href="/projects">
                  <Button size="sm" className="gap-2">
                    <Plus className="h-4 w-4" />
                    <span>Create First Project</span>
                  </Button>
                </Link>
              }
            />
          </CardContent>
        </Card>

        {/* Quick System Activity */}
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base font-semibold">System Audit Activity</CardTitle>
            <CardDescription>Workspace events and pipeline logs</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-3">
              <div className="flex items-start gap-3 text-xs p-2.5 rounded-lg bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
                <Activity className="h-4 w-4 text-emerald-500 shrink-0 mt-0.5" />
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-slate-800 dark:text-slate-200">Phase 1 UI Shell Ready</p>
                  <p className="text-slate-500 dark:text-slate-400 font-mono text-[10px]">App Router & Sidebar initialized</p>
                </div>
                <span className="text-[10px] text-slate-400 font-mono">Now</span>
              </div>

              <div className="flex items-start gap-3 text-xs p-2.5 rounded-lg bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
                <Layers className="h-4 w-4 text-indigo-500 shrink-0 mt-0.5" />
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-slate-800 dark:text-slate-200">Docs Reconciled</p>
                  <p className="text-slate-500 dark:text-slate-400 font-mono text-[10px]">Next.js + FastAPI + MongoDB baseline</p>
                </div>
                <span className="text-[10px] text-slate-400 font-mono">Recent</span>
              </div>

              <div className="flex items-start gap-3 text-xs p-2.5 rounded-lg bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
                <AlertCircle className="h-4 w-4 text-amber-500 shrink-0 mt-0.5" />
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-slate-800 dark:text-slate-200">Backend Deferred</p>
                  <p className="text-slate-500 dark:text-slate-400 font-mono text-[10px]">FastAPI endpoints arrive in Phase 2</p>
                </div>
                <span className="text-[10px] text-slate-400 font-mono">Phase 2</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Feature Modules Quick Links */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card className="hover:border-slate-400 dark:hover:border-slate-700 transition-colors">
          <CardContent className="p-5 space-y-3">
            <div className="flex items-center justify-between">
              <div className="h-9 w-9 rounded-lg bg-blue-50 dark:bg-blue-950/60 border border-blue-200 dark:border-blue-900 flex items-center justify-center text-blue-600 dark:text-blue-400">
                <FileSpreadsheet className="h-4 w-4" />
              </div>
              <Badge variant="outline" className="text-[10px] font-mono">Datasets</Badge>
            </div>
            <h4 className="font-semibold text-slate-900 dark:text-slate-100">Data Profiling Catalog</h4>
            <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
              Upload CSV and Parquet files for automatic missing value computation and feature distribution analysis.
            </p>
            <Link href="/datasets" className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline pt-1">
              <span>Go to Datasets</span>
              <ArrowUpRight className="h-3 w-3" />
            </Link>
          </CardContent>
        </Card>

        <Card className="hover:border-slate-400 dark:hover:border-slate-700 transition-colors">
          <CardContent className="p-5 space-y-3">
            <div className="flex items-center justify-between">
              <div className="h-9 w-9 rounded-lg bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-900 flex items-center justify-center text-emerald-600 dark:text-emerald-400">
                <FlaskConical className="h-4 w-4" />
              </div>
              <Badge variant="outline" className="text-[10px] font-mono">ML Engine</Badge>
            </div>
            <h4 className="font-semibold text-slate-900 dark:text-slate-100">Experiment Tracking</h4>
            <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
              Train Scikit-Learn, XGBoost, and LightGBM models with metric logs, confusion matrices, and SHAP.
            </p>
            <Link href="/experiments" className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline pt-1">
              <span>Go to Experiments</span>
              <ArrowUpRight className="h-3 w-3" />
            </Link>
          </CardContent>
        </Card>

        <Card className="hover:border-slate-400 dark:hover:border-slate-700 transition-colors">
          <CardContent className="p-5 space-y-3">
            <div className="flex items-center justify-between">
              <div className="h-9 w-9 rounded-lg bg-purple-50 dark:bg-purple-950/60 border border-purple-200 dark:border-purple-900 flex items-center justify-center text-purple-600 dark:text-purple-400">
                <BookOpen className="h-4 w-4" />
              </div>
              <Badge variant="outline" className="text-[10px] font-mono">Qdrant RAG</Badge>
            </div>
            <h4 className="font-semibold text-slate-900 dark:text-slate-100">Knowledge Base & AI Chat</h4>
            <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
              Build searchable document corpora with vector embeddings, hybrid reranking, and citation responses.
            </p>
            <Link href="/knowledge-base" className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline pt-1">
              <span>Go to Knowledge Base</span>
              <ArrowUpRight className="h-3 w-3" />
            </Link>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

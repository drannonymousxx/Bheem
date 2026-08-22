import Link from "next/link";
import { BrainCircuit, ArrowRight, Database, FlaskConical, BookOpen, Layers, Terminal, Server, ShieldCheck, Box } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col selection:bg-indigo-500 selection:text-white">
      {/* Top Header */}
      <header className="h-16 border-b border-slate-800 px-6 md:px-12 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="h-9 w-9 rounded-xl bg-indigo-600 flex items-center justify-center text-white">
            <BrainCircuit className="h-5 w-5" />
          </div>
          <span className="font-bold text-lg tracking-tight font-mono">
            Bheem Workspace
          </span>
          <Badge variant="outline" className="text-[10px] font-mono border-indigo-800 text-indigo-400">
            Phase 1
          </Badge>
        </div>

        <div className="flex items-center gap-4">
          <Link href="/dashboard">
            <Button size="sm" className="gap-2">
              <span>Launch Workspace</span>
              <ArrowRight className="h-4 w-4" />
            </Button>
          </Link>
        </div>
      </header>

      {/* Hero Section */}
      <main className="flex-1 max-w-6xl mx-auto px-6 py-16 md:py-24 flex flex-col items-center text-center space-y-8">
        <Badge variant="outline" className="px-3 py-1 border-indigo-800/80 bg-indigo-950/40 text-indigo-300 text-xs font-mono">
          Desktop-First AI & Data Science Platform
        </Badge>

        <h1 className="text-4xl md:text-6xl font-extrabold tracking-tight text-white max-w-3xl leading-tight">
          Unified Environment for Data, Models, & Grounded AI
        </h1>

        <p className="text-slate-400 text-lg max-w-2xl leading-relaxed">
          Bheem combines dataset ingestion, automated profiling, machine learning experiment tracking, and Retrieval-Augmented Generation into a high-density desktop workspace.
        </p>

        <div className="flex flex-wrap items-center justify-center gap-4 pt-4">
          <Link href="/dashboard">
            <Button size="lg" className="gap-2 text-base px-8 h-12">
              <span>Enter Workspace Dashboard</span>
              <ArrowRight className="h-5 w-5" />
            </Button>
          </Link>
          <Link href="/projects">
            <Button size="lg" variant="outline" className="text-base px-6 h-12 border-slate-800 text-slate-300 hover:bg-slate-900">
              <span>View Projects Hub</span>
            </Button>
          </Link>
        </div>

        {/* Feature Cards Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 w-full pt-16 text-left">
          <Card className="bg-slate-900/60 border-slate-800">
            <CardContent className="p-6 space-y-3">
              <div className="h-10 w-10 rounded-lg bg-indigo-950 border border-indigo-800 flex items-center justify-center text-indigo-400">
                <Database className="h-5 w-5" />
              </div>
              <h3 className="text-lg font-semibold text-white">Dataset Management</h3>
              <p className="text-sm text-slate-400 leading-relaxed">
                Ingest CSV, TSV, and Parquet files with automated column data profiling, summary statistics, and missing value checks.
              </p>
            </CardContent>
          </Card>

          <Card className="bg-slate-900/60 border-slate-800">
            <CardContent className="p-6 space-y-3">
              <div className="h-10 w-10 rounded-lg bg-indigo-950 border border-indigo-800 flex items-center justify-center text-indigo-400">
                <FlaskConical className="h-5 w-5" />
              </div>
              <h3 className="text-lg font-semibold text-white">Experiment Tracking</h3>
              <p className="text-sm text-slate-400 leading-relaxed">
                Train classification and regression models (XGBoost, Scikit-Learn, LightGBM) with metric comparison and SHAP explainability.
              </p>
            </CardContent>
          </Card>

          <Card className="bg-slate-900/60 border-slate-800">
            <CardContent className="p-6 space-y-3">
              <div className="h-10 w-10 rounded-lg bg-indigo-950 border border-indigo-800 flex items-center justify-center text-indigo-400">
                <BookOpen className="h-5 w-5" />
              </div>
              <h3 className="text-lg font-semibold text-white">RAG Laboratory</h3>
              <p className="text-sm text-slate-400 leading-relaxed">
                Build searchable document knowledge bases using Qdrant vector search, BM25 hybrid retrieval, cross-encoder reranking, and evaluations.
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Tech Stack Banner */}
        <div className="w-full pt-12 border-t border-slate-900 flex flex-wrap items-center justify-between gap-4 text-xs font-mono text-slate-500">
          <div className="flex items-center gap-2">
            <Server className="h-4 w-4 text-indigo-400" />
            <span>FastAPI + Python 3.11 Backend</span>
          </div>
          <div className="flex items-center gap-2">
            <Terminal className="h-4 w-4 text-emerald-400" />
            <span>MongoDB Primary Store</span>
          </div>
          <div className="flex items-center gap-2">
            <Layers className="h-4 w-4 text-amber-400" />
            <span>Qdrant Vector DB</span>
          </div>
          <div className="flex items-center gap-2">
            <Box className="h-4 w-4 text-cyan-400" />
            <span>Next.js App Router Client</span>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="py-6 border-t border-slate-900 text-center text-xs text-slate-500 font-mono">
        Bheem Architecture — Phase 1 Frontend Foundation Established
      </footer>
    </div>
  );
}

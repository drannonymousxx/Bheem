"use client";

import React, { useState, useEffect } from "react";
import { CheckCircle2, Play, LineChart, ShieldCheck, Target, Layers, Folder, AlertCircle } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { MetricCard } from "@/components/shared/metric-card";
import { EmptyState } from "@/components/shared/empty-state";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import {
  fetchProjects,
  fetchProjectEvaluations,
  runEvaluation,
  Project,
  EvaluationResponse,
} from "@/lib/api";

export default function EvaluationsPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<string>("");
  const [evaluations, setEvaluations] = useState<EvaluationResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [evaluating, setEvaluating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Form states for benchmark runner
  const [benchmarkName, setBenchmarkName] = useState("RAG Quality Benchmark Suite");
  const [sampleQuery, setSampleQuery] = useState("What vector database is used by Bheem?");
  const [sampleGroundTruth, setSampleGroundTruth] = useState("Bheem uses Qdrant vector database for embedding indexing and retrieval.");
  const [selectedEval, setSelectedEval] = useState<EvaluationResponse | null>(null);

  useEffect(() => {
    async function loadProjects() {
      try {
        const projs = await fetchProjects();
        setProjects(projs);
        if (projs.length > 0) {
          setSelectedProjectId(projs[0].id);
        }
      } catch (err: any) {
        setError(err.message || "Failed to load projects.");
      } finally {
        setLoading(false);
      }
    }
    loadProjects();
  }, []);

  useEffect(() => {
    if (!selectedProjectId) return;
    async function loadEvaluations() {
      setLoading(true);
      try {
        const data = await fetchProjectEvaluations(selectedProjectId);
        setEvaluations(data);
        if (data.length > 0) {
          setSelectedEval(data[0]);
        } else {
          setSelectedEval(null);
        }
      } catch (err: any) {
        setError(err.message || "Failed to load project evaluations.");
      } finally {
        setLoading(false);
      }
    }
    loadEvaluations();
  }, [selectedProjectId]);

  const handleRunBenchmark = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedProjectId) return;
    setEvaluating(true);
    setError(null);
    try {
      const newEval = await runEvaluation(selectedProjectId, {
        name: benchmarkName,
        test_cases: [
          {
            query: sampleQuery,
            ground_truth: sampleGroundTruth,
          },
        ],
      });
      setEvaluations((prev) => [newEval, ...prev]);
      setSelectedEval(newEval);
    } catch (err: any) {
      setError(err.message || "Evaluation benchmark failed.");
    } finally {
      setEvaluating(false);
    }
  };

  const latestMetrics = selectedEval?.metrics || {
    faithfulness: 0,
    answer_relevance: 0,
    context_precision: 0,
    context_recall: 0,
    overall_score: 0,
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="RAG Quality & Retrieval Evaluation Dashboard"
        description="Measure retrieval and grounded answer quality (Faithfulness, Answer Relevance, Context Precision & Recall)."
      >
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2 bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg px-3 py-1.5 text-xs">
            <Folder className="h-4 w-4 text-indigo-400" />
            <select
              value={selectedProjectId}
              onChange={(e) => setSelectedProjectId(e.target.value)}
              className="bg-transparent text-slate-800 dark:text-slate-200 focus:outline-none cursor-pointer"
            >
              {projects.map((p) => (
                <option key={p.id} value={p.id} className="bg-slate-900 text-slate-200">
                  {p.name}
                </option>
              ))}
            </select>
          </div>
        </div>
      </PageHeader>

      {error && (
        <div className="p-4 rounded-lg bg-rose-500/10 border border-rose-500/20 text-rose-400 text-sm flex items-center gap-2">
          <AlertCircle className="h-4 w-4" />
          <span>{error}</span>
        </div>
      )}

      {/* Target Metrics Overview */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Faithfulness"
          value={selectedEval ? `${(latestMetrics.faithfulness * 100).toFixed(1)}%` : "-- %"}
          subtitle="Grounded claims vs context"
          icon={ShieldCheck}
          badgeText="Grounding"
          isPlaceholder={!selectedEval}
        />
        <MetricCard
          title="Answer Relevance"
          value={selectedEval ? `${(latestMetrics.answer_relevance * 100).toFixed(1)}%` : "-- %"}
          subtitle="Query alignment score"
          icon={Target}
          badgeText="Relevance"
          isPlaceholder={!selectedEval}
        />
        <MetricCard
          title="Context Precision"
          value={selectedEval ? `${(latestMetrics.context_precision * 100).toFixed(1)}%` : "-- %"}
          subtitle="Rank-weighted accuracy"
          icon={LineChart}
          badgeText="Precision"
          isPlaceholder={!selectedEval}
        />
        <MetricCard
          title="Context Recall"
          value={selectedEval ? `${(latestMetrics.context_recall * 100).toFixed(1)}%` : "-- %"}
          subtitle="Ground truth fact coverage"
          icon={CheckCircle2}
          badgeText="Recall"
          isPlaceholder={!selectedEval}
        />
      </div>

      {/* Benchmark Execution Card */}
      <Card>
        <CardHeader>
          <CardTitle className="text-base font-semibold flex items-center gap-2">
            <Play className="h-4 w-4 text-emerald-400" />
            <span>Run Benchmark Test Suite</span>
          </CardTitle>
          <CardDescription>
            Execute real-time evaluation benchmarks across project documents and grounded answers.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleRunBenchmark} className="space-y-4 max-w-3xl">
            <div>
              <label className="block text-xs font-semibold uppercase text-slate-500 dark:text-slate-400 mb-1">
                Benchmark Name
              </label>
              <Input
                value={benchmarkName}
                onChange={(e) => setBenchmarkName(e.target.value)}
                className="text-xs"
                required
              />
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold uppercase text-slate-500 dark:text-slate-400 mb-1">
                  Evaluation Query
                </label>
                <Input
                  value={sampleQuery}
                  onChange={(e) => setSampleQuery(e.target.value)}
                  className="text-xs"
                  required
                />
              </div>
              <div>
                <label className="block text-xs font-semibold uppercase text-slate-500 dark:text-slate-400 mb-1">
                  Expected Ground Truth
                </label>
                <Input
                  value={sampleGroundTruth}
                  onChange={(e) => setSampleGroundTruth(e.target.value)}
                  className="text-xs"
                  required
                />
              </div>
            </div>

            <Button type="submit" size="sm" disabled={evaluating} className="gap-2">
              <Play className="h-4 w-4" />
              <span>{evaluating ? "Executing Benchmark..." : "Run Evaluation Benchmark"}</span>
            </Button>
          </form>
        </CardContent>
      </Card>

      {/* Evaluation Runs History */}
      {evaluations.length === 0 ? (
        <EmptyState
          icon={CheckCircle2}
          title="No Evaluation Runs Yet"
          description="Run automated evaluation benchmarks to grade Faithfulness, Answer Relevance, Context Precision, and Context Recall."
          phaseBadge="Deterministic Benchmark"
        />
      ) : (
        <Card>
          <CardHeader>
            <CardTitle className="text-base font-semibold flex items-center justify-between">
              <span>Historical Evaluation Runs ({evaluations.length})</span>
              {selectedEval && (
                <Badge variant="outline" className="font-mono text-xs border-indigo-500 text-indigo-400">
                  Overall Score: {(selectedEval.metrics.overall_score * 100).toFixed(1)}%
                </Badge>
              )}
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="overflow-x-auto border border-slate-200 dark:border-slate-800 rounded-lg">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-100 dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-400">
                  <tr>
                    <th className="p-3">Benchmark Name</th>
                    <th className="p-3">Faithfulness</th>
                    <th className="p-3">Relevance</th>
                    <th className="p-3">Precision</th>
                    <th className="p-3">Recall</th>
                    <th className="p-3">Overall</th>
                    <th className="p-3">Date</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200 dark:divide-slate-800 font-mono text-slate-800 dark:text-slate-200">
                  {evaluations.map((ev) => (
                    <tr
                      key={ev.id}
                      onClick={() => setSelectedEval(ev)}
                      className={`cursor-pointer hover:bg-slate-50 dark:hover:bg-slate-900/50 ${
                        selectedEval?.id === ev.id ? "bg-indigo-500/10 font-semibold" : ""
                      }`}
                    >
                      <td className="p-3">{ev.name}</td>
                      <td className="p-3 text-emerald-400">{(ev.metrics.faithfulness * 100).toFixed(1)}%</td>
                      <td className="p-3 text-indigo-400">{(ev.metrics.answer_relevance * 100).toFixed(1)}%</td>
                      <td className="p-3 text-sky-400">{(ev.metrics.context_precision * 100).toFixed(1)}%</td>
                      <td className="p-3 text-amber-400">{(ev.metrics.context_recall * 100).toFixed(1)}%</td>
                      <td className="p-3 font-bold text-indigo-300">{(ev.metrics.overall_score * 100).toFixed(1)}%</td>
                      <td className="p-3 text-slate-500">{new Date(ev.created_at).toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {selectedEval && selectedEval.test_cases.length > 0 && (
              <div className="p-4 rounded-lg bg-slate-900 border border-slate-800 space-y-2">
                <h4 className="text-xs font-semibold text-slate-400 uppercase">
                  Test Case Breakdown: {selectedEval.name}
                </h4>
                {selectedEval.test_cases.map((tc, idx) => (
                  <div key={idx} className="p-3 rounded bg-slate-950 border border-slate-800/80 text-xs space-y-1">
                    <p className="font-semibold text-slate-200">Q: {tc.query}</p>
                    {tc.ground_truth && <p className="text-emerald-400 font-mono">Expected: {tc.ground_truth}</p>}
                    <p className="text-slate-300">Answer: {tc.generated_answer}</p>
                    <div className="flex gap-4 pt-1 font-mono text-[11px] text-slate-400">
                      <span>Faithfulness: {(tc.faithfulness * 100).toFixed(1)}%</span>
                      <span>Relevance: {(tc.answer_relevance * 100).toFixed(1)}%</span>
                      <span>Precision: {(tc.context_precision * 100).toFixed(1)}%</span>
                      <span>Recall: {(tc.context_recall * 100).toFixed(1)}%</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}

"use client";

import React, { useState, useEffect, use } from "react";
import Link from "next/link";
import {
  FlaskConical,
  ArrowLeft,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  XCircle,
  Play,
  Cpu,
  BarChart3,
  Sliders,
  Database,
  Layers,
} from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { fetchExperiment, runExperiment, Experiment } from "@/lib/api";

export default function ExperimentDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const resolvedParams = use(params);
  const experimentId = resolvedParams.id;

  const [experiment, setExperiment] = useState<Experiment | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [running, setRunning] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    if (experimentId) {
      loadExperimentData(experimentId);
    }
  }, [experimentId]);

  async function loadExperimentData(id: string) {
    setLoading(true);
    setErrorMsg(null);
    try {
      const data = await fetchExperiment(id);
      setExperiment(data);
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to load experiment details.");
    } finally {
      setLoading(false);
    }
  }

  async function handleRerun() {
    if (!experiment) return;
    setRunning(true);
    setErrorMsg(null);
    try {
      const updated = await runExperiment(experiment.id);
      setExperiment(updated);
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to re-run experiment.");
    } finally {
      setRunning(false);
    }
  }

  if (loading) {
    return (
      <div className="p-12 text-center text-slate-400 flex flex-col items-center justify-center gap-3">
        <RefreshCw className="h-8 w-8 animate-spin text-indigo-400" />
        <p className="text-sm">Loading experiment results & metrics...</p>
      </div>
    );
  }

  if (errorMsg || !experiment) {
    return (
      <div className="space-y-6">
        <Link href="/experiments">
          <Button variant="ghost" size="sm" className="gap-2 text-slate-400 hover:text-white">
            <ArrowLeft className="h-4 w-4" />
            <span>Back to Experiments</span>
          </Button>
        </Link>
        <div className="p-6 bg-rose-500/10 border border-rose-500/30 rounded-lg text-rose-400 text-sm flex items-center gap-3">
          <AlertCircle className="h-5 w-5 shrink-0" />
          <span>{errorMsg || "Experiment not found."}</span>
        </div>
      </div>
    );
  }

  const metrics = experiment.metrics;
  const cm = experiment.confusion_matrix;

  return (
    <div className="space-y-6">
      {/* Header Bar */}
      <div className="flex items-center justify-between">
        <Link href="/experiments">
          <Button variant="ghost" size="sm" className="gap-2 text-slate-400 hover:text-white">
            <ArrowLeft className="h-4 w-4" />
            <span>Back to Hub</span>
          </Button>
        </Link>

        <div className="flex items-center gap-2">
          <Button
            size="sm"
            onClick={handleRerun}
            disabled={running}
            className="gap-2 bg-indigo-600 hover:bg-indigo-500 text-white"
          >
            <RefreshCw className={`h-4 w-4 ${running ? "animate-spin" : ""}`} />
            <span>{running ? "Re-running..." : "Re-run Experiment"}</span>
          </Button>
        </div>
      </div>

      <PageHeader
        title={experiment.name}
        description={
          experiment.description ||
          `Model: ${experiment.model_type} | Target Column: ${experiment.target_column}`
        }
      >
        <div className="flex items-center gap-2">
          <Badge
            className={
              experiment.status === "completed"
                ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/30"
                : experiment.status === "training"
                ? "bg-amber-500/10 text-amber-400 border-amber-500/30"
                : "bg-rose-500/10 text-rose-400 border-rose-500/30"
            }
          >
            {experiment.status.toUpperCase()}
          </Badge>
          <Badge variant="outline" className="border-indigo-800 text-indigo-400 uppercase font-mono">
            {experiment.problem_type}
          </Badge>
        </div>
      </PageHeader>

      {/* Failure Banner */}
      {experiment.status === "failed" && (
        <div className="p-4 bg-rose-500/10 border border-rose-500/30 rounded-lg text-rose-400 text-sm space-y-1">
          <div className="flex items-center gap-2 font-semibold">
            <XCircle className="h-4 w-4" />
            <span>Training Run Failed</span>
          </div>
          <p className="text-xs text-rose-300/80">{experiment.error_message}</p>
        </div>
      )}

      {/* CLASSIFICATION RESULTS */}
      {experiment.problem_type === "classification" && metrics && (
        <div className="space-y-6">
          <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
            <Card className="bg-slate-900/60 border-slate-800">
              <CardContent className="p-4 text-center">
                <span className="text-[10px] text-slate-500 font-mono">ACCURACY</span>
                <p className="text-xl font-bold text-emerald-400 font-mono mt-1">
                  {(metrics.accuracy * 100).toFixed(1)}%
                </p>
              </CardContent>
            </Card>

            <Card className="bg-slate-900/60 border-slate-800">
              <CardContent className="p-4 text-center">
                <span className="text-[10px] text-slate-500 font-mono">F1 SCORE</span>
                <p className="text-xl font-bold text-indigo-400 font-mono mt-1">
                  {metrics.f1_score.toFixed(3)}
                </p>
              </CardContent>
            </Card>

            <Card className="bg-slate-900/60 border-slate-800">
              <CardContent className="p-4 text-center">
                <span className="text-[10px] text-slate-500 font-mono">PRECISION</span>
                <p className="text-xl font-bold text-slate-200 font-mono mt-1">
                  {metrics.precision.toFixed(3)}
                </p>
              </CardContent>
            </Card>

            <Card className="bg-slate-900/60 border-slate-800">
              <CardContent className="p-4 text-center">
                <span className="text-[10px] text-slate-500 font-mono">RECALL</span>
                <p className="text-xl font-bold text-slate-200 font-mono mt-1">
                  {metrics.recall.toFixed(3)}
                </p>
              </CardContent>
            </Card>

            <Card className="bg-slate-900/60 border-slate-800">
              <CardContent className="p-4 text-center">
                <span className="text-[10px] text-slate-500 font-mono">ROC-AUC</span>
                <p className="text-xl font-bold text-purple-400 font-mono mt-1">
                  {metrics.roc_auc !== null && metrics.roc_auc !== undefined
                    ? metrics.roc_auc.toFixed(3)
                    : "N/A"}
                </p>
              </CardContent>
            </Card>
          </div>

          {/* Confusion Matrix Card */}
          {cm && cm.matrix && cm.matrix.length > 0 && (
            <Card className="bg-slate-900/60 border-slate-800">
              <CardHeader>
                <CardTitle className="text-sm text-slate-200 flex items-center gap-2">
                  <BarChart3 className="h-4 w-4 text-indigo-400" />
                  <span>Confusion Matrix Grid</span>
                </CardTitle>
                <CardDescription className="text-xs text-slate-400">
                  Actual classes vs Predicted classes evaluation matrix
                </CardDescription>
              </CardHeader>
              <CardContent className="p-6 flex flex-col items-center">
                <div className="space-y-2">
                  <div className="text-center text-xs font-mono text-slate-400 mb-2">PREDICTED CLASS</div>
                  <div className="flex items-center gap-3">
                    <div className="text-xs font-mono text-slate-400 -rotate-90 origin-center whitespace-nowrap">
                      ACTUAL CLASS
                    </div>

                    <div className="bg-slate-950 p-4 rounded-lg border border-slate-800 font-mono">
                      <table className="border-collapse">
                        <thead>
                          <tr>
                            <th className="p-2 text-[10px] text-slate-500"></th>
                            {cm.labels.map((lbl) => (
                              <th key={lbl} className="p-2 text-xs text-indigo-400 font-semibold border-b border-slate-800">
                                {lbl}
                              </th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          {cm.matrix.map((row, rIdx) => (
                            <tr key={rIdx}>
                              <td className="p-2 text-xs text-indigo-400 font-semibold border-r border-slate-800 text-right pr-3">
                                {cm.labels[rIdx]}
                              </td>
                              {row.map((val, cIdx) => (
                                <td
                                  key={cIdx}
                                  className={`p-4 text-center text-sm font-bold rounded m-1 ${
                                    rIdx === cIdx
                                      ? "bg-indigo-600/30 text-indigo-200 border border-indigo-500/40"
                                      : "bg-slate-900 text-slate-400 border border-slate-800"
                                  }`}
                                >
                                  {val}
                                </td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      )}

      {/* REGRESSION RESULTS */}
      {experiment.problem_type === "regression" && metrics && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <Card className="bg-slate-900/60 border-slate-800">
            <CardContent className="p-4 text-center">
              <span className="text-[10px] text-slate-500 font-mono">R² SCORE</span>
              <p className="text-xl font-bold text-emerald-400 font-mono mt-1">
                {metrics.r2_score.toFixed(3)}
              </p>
            </CardContent>
          </Card>

          <Card className="bg-slate-900/60 border-slate-800">
            <CardContent className="p-4 text-center">
              <span className="text-[10px] text-slate-500 font-mono">RMSE</span>
              <p className="text-xl font-bold text-indigo-400 font-mono mt-1">
                {metrics.rmse.toLocaleString()}
              </p>
            </CardContent>
          </Card>

          <Card className="bg-slate-900/60 border-slate-800">
            <CardContent className="p-4 text-center">
              <span className="text-[10px] text-slate-500 font-mono">MAE</span>
              <p className="text-xl font-bold text-slate-200 font-mono mt-1">
                {metrics.mae.toLocaleString()}
              </p>
            </CardContent>
          </Card>

          <Card className="bg-slate-900/60 border-slate-800">
            <CardContent className="p-4 text-center">
              <span className="text-[10px] text-slate-500 font-mono">MSE</span>
              <p className="text-xl font-bold text-slate-200 font-mono mt-1">
                {metrics.mse.toLocaleString()}
              </p>
            </CardContent>
          </Card>
        </div>
      )}

      {/* CONFIGURATION & FEATURE SELECTION CARD */}
      <Card className="bg-slate-900/60 border-slate-800">
        <CardHeader>
          <CardTitle className="text-sm text-slate-200 flex items-center gap-2">
            <Sliders className="h-4 w-4 text-indigo-400" />
            <span>Experiment Parameters & Data Configuration</span>
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4 text-xs font-mono">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="p-3 bg-slate-950/60 rounded border border-slate-800 space-y-1">
              <span className="text-slate-500 text-[10px]">MODEL & ALGORITHM</span>
              <p className="text-slate-200 font-semibold">{experiment.model_type}</p>
              <div className="text-[11px] text-slate-400 pt-1">
                Parameters: {JSON.stringify(experiment.model_parameters)}
              </div>
            </div>

            <div className="p-3 bg-slate-950/60 rounded border border-slate-800 space-y-1">
              <span className="text-slate-500 text-[10px]">PREPROCESSING & SPLIT</span>
              <p className="text-slate-200 font-semibold">
                Test Split: {(experiment.preprocessing_config.test_size * 100).toFixed(0)}% | Seed:{" "}
                {experiment.preprocessing_config.random_state}
              </p>
              <div className="text-[11px] text-slate-400 pt-1">
                Averaging: {experiment.preprocessing_config.averaging_strategy}
              </div>
            </div>
          </div>

          <div className="p-3 bg-slate-950/60 rounded border border-slate-800 space-y-2">
            <div className="flex justify-between">
              <span className="text-slate-500 text-[10px]">TARGET COLUMN (y)</span>
              <span className="text-indigo-400 font-semibold">{experiment.target_column}</span>
            </div>
            <div className="pt-2 border-t border-slate-800">
              <span className="text-slate-500 text-[10px] block mb-1">
                FEATURE COLUMNS ({experiment.feature_columns.length})
              </span>
              <div className="flex flex-wrap gap-1.5">
                {experiment.feature_columns.map((col) => (
                  <Badge key={col} variant="outline" className="text-[10px] text-slate-300 border-slate-700">
                    {col}
                  </Badge>
                ))}
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

"use client";

import React, { useState, useEffect } from "react";
import { Activity, Play, Terminal, Clock, CheckCircle2, AlertCircle, Folder, RefreshCw } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { MetricCard } from "@/components/shared/metric-card";
import { EmptyState } from "@/components/shared/empty-state";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { fetchProjects, fetchProjectExperiments, Project, Experiment } from "@/lib/api";

export default function TrainingPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<string>("");
  const [experiments, setExperiments] = useState<Experiment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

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

  const loadJobs = async () => {
    if (!selectedProjectId) return;
    setLoading(true);
    setError(null);
    try {
      const data = await fetchProjectExperiments(selectedProjectId);
      setExperiments(data);
    } catch (err: any) {
      setError(err.message || "Failed to load training jobs.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadJobs();
  }, [selectedProjectId]);

  const runningCount = experiments.filter((e) => e.status === "training").length;
  const queuedCount = experiments.filter((e) => e.status === "created").length;
  const completedCount = experiments.filter((e) => e.status === "completed").length;
  const failedCount = experiments.filter((e) => e.status === "failed").length;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Training Job Queue & Execution Monitor"
        description="Monitor machine learning model training runs, background worker status, and execution logs."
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
          <Button size="sm" variant="outline" onClick={loadJobs} className="gap-2">
            <RefreshCw className="h-3.5 w-3.5" />
            <span>Refresh</span>
          </Button>
        </div>
      </PageHeader>

      {/* Queue Status Overview */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Running Jobs"
          value={runningCount}
          subtitle="Active training tasks"
          icon={Activity}
          badgeText="Active"
          isPlaceholder={false}
        />
        <MetricCard
          title="Queued Jobs"
          value={queuedCount}
          subtitle="Created runs pending"
          icon={Clock}
          badgeText="Pending"
          isPlaceholder={false}
        />
        <MetricCard
          title="Completed Jobs"
          value={completedCount}
          subtitle="Successful runs"
          icon={CheckCircle2}
          badgeText="Completed"
          isPlaceholder={false}
        />
        <MetricCard
          title="Failed Jobs"
          value={failedCount}
          subtitle="Training errors"
          icon={AlertCircle}
          badgeText="Failed"
          isPlaceholder={false}
        />
      </div>

      {/* Jobs Table */}
      {experiments.length === 0 ? (
        <EmptyState
          icon={Activity}
          title="No Training Jobs Found"
          description="Create and execute machine learning experiments in the Experiments Hub to view execution status and logs."
          phaseBadge="ML Training Pipeline"
        />
      ) : (
        <Card>
          <CardHeader>
            <CardTitle className="text-base font-semibold flex items-center justify-between">
              <span>Training Jobs Execution History ({experiments.length})</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto border border-slate-200 dark:border-slate-800 rounded-lg">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-100 dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-400">
                  <tr>
                    <th className="p-3">Experiment Name</th>
                    <th className="p-3">Problem Type</th>
                    <th className="p-3">Model Type</th>
                    <th className="p-3">Status</th>
                    <th className="p-3">Primary Metric</th>
                    <th className="p-3">Date</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200 dark:divide-slate-800 font-mono text-slate-800 dark:text-slate-200">
                  {experiments.map((exp) => (
                    <tr key={exp.id} className="hover:bg-slate-50 dark:hover:bg-slate-900/50">
                      <td className="p-3 font-semibold text-slate-200">{exp.name}</td>
                      <td className="p-3 capitalize">{exp.problem_type}</td>
                      <td className="p-3 text-slate-400">{exp.model_type}</td>
                      <td className="p-3">
                        <Badge
                          variant="outline"
                          className={`font-mono text-xs ${
                            exp.status === "completed"
                              ? "border-emerald-500 text-emerald-400"
                              : exp.status === "failed"
                              ? "border-rose-500 text-rose-400"
                              : exp.status === "training"
                              ? "border-amber-500 text-amber-400"
                              : "border-slate-500 text-slate-400"
                          }`}
                        >
                          {exp.status}
                        </Badge>
                      </td>
                      <td className="p-3 text-indigo-400">
                        {exp.metrics
                          ? exp.problem_type === "classification"
                            ? `Accuracy: ${(exp.metrics.accuracy * 100).toFixed(1)}%`
                            : `R²: ${exp.metrics.r2?.toFixed(3)}`
                          : "--"}
                      </td>
                      <td className="p-3 text-slate-500">{new Date(exp.created_at).toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}

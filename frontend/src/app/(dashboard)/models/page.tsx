"use client";

import React, { useState, useEffect } from "react";
import { Box, Plus, Download, Cpu, Layers, CheckCircle2, AlertCircle, Folder, Play, Sparkles } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { EmptyState } from "@/components/shared/empty-state";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import {
  fetchProjects,
  fetchProjectExperiments,
  fetchProjectModels,
  registerModel,
  getModelDownloadUrl,
  predictModel,
  Project,
  Experiment,
  RegisteredModel,
  ModelPredictResponse,
} from "@/lib/api";

export default function ModelsPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<string>("");
  const [experiments, setExperiments] = useState<Experiment[]>([]);
  const [models, setModels] = useState<RegisteredModel[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Registration state
  const [selectedExpId, setSelectedExpId] = useState<string>("");
  const [modelName, setModelName] = useState("");
  const [modelDescription, setModelDescription] = useState("");
  const [registering, setRegistering] = useState(false);

  // Prediction Drawer State
  const [activePredictModel, setActivePredictModel] = useState<RegisteredModel | null>(null);
  const [featureInputs, setFeatureInputs] = useState<Record<string, string>>({});
  const [predicting, setPredicting] = useState(false);
  const [predictionResult, setPredictionResult] = useState<ModelPredictResponse | null>(null);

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
    async function loadData() {
      setLoading(true);
      setError(null);
      try {
        const [exps, mods] = await Promise.all([
          fetchProjectExperiments(selectedProjectId),
          fetchProjectModels(selectedProjectId),
        ]);
        setExperiments(exps.filter((e) => e.status === "completed"));
        setModels(mods);
        if (exps.filter((e) => e.status === "completed").length > 0) {
          const firstExp = exps.find((e) => e.status === "completed");
          if (firstExp) {
            setSelectedExpId(firstExp.id);
            setModelName(firstExp.name);
          }
        }
      } catch (err: any) {
        setError(err.message || "Failed to load models/experiments.");
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, [selectedProjectId]);

  const handleRegisterModel = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedProjectId || !selectedExpId || !modelName) return;
    setRegistering(true);
    setError(null);
    try {
      const reg = await registerModel(selectedProjectId, {
        experiment_id: selectedExpId,
        name: modelName,
        description: modelDescription,
      });
      setModels((prev) => [reg, ...prev]);
      setModelDescription("");
    } catch (err: any) {
      setError(err.message || "Model registration failed.");
    } finally {
      setRegistering(false);
    }
  };

  const openPredictDrawer = (mod: RegisteredModel) => {
    setActivePredictModel(mod);
    const initialInputs: Record<string, string> = {};
    mod.feature_columns.forEach((col) => {
      initialInputs[col] = "0";
    });
    setFeatureInputs(initialInputs);
    setPredictionResult(null);
  };

  const handleRunPredict = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activePredictModel) return;
    setPredicting(true);
    setError(null);
    try {
      const parsedInputs: Record<string, any> = {};
      Object.entries(featureInputs).forEach(([k, v]) => {
        const num = Number(v);
        parsedInputs[k] = isNaN(num) ? v : num;
      });

      const res = await predictModel(activePredictModel.id, [parsedInputs]);
      setPredictionResult(res);
    } catch (err: any) {
      setError(err.message || "Model inference failed.");
    } finally {
      setPredicting(false);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Model Registry & Real-Time Inference"
        description="Manage versioned model artifacts (.joblib binaries), export trained pipelines, and run real-time predictions."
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

      {/* Model Registration Card */}
      <Card>
        <CardHeader>
          <CardTitle className="text-base font-semibold flex items-center gap-2">
            <Plus className="h-4 w-4 text-indigo-400" />
            <span>Publish Model from Experiment</span>
          </CardTitle>
          <CardDescription>
            Publish a completed scikit-learn experiment into the versioned model registry.
          </CardDescription>
        </CardHeader>
        <CardContent>
          {experiments.length === 0 ? (
            <p className="text-xs text-slate-400">
              No completed experiment runs found in this project. Train an experiment first in the Experiments Hub.
            </p>
          ) : (
            <form onSubmit={handleRegisterModel} className="space-y-4 max-w-3xl">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold uppercase text-slate-500 dark:text-slate-400 mb-1">
                    Source Experiment Run
                  </label>
                  <select
                    value={selectedExpId}
                    onChange={(e) => setSelectedExpId(e.target.value)}
                    className="w-full h-9 rounded-md border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-900 px-3 py-1 text-xs text-slate-200 focus:outline-none"
                  >
                    {experiments.map((exp) => (
                      <option key={exp.id} value={exp.id}>
                        {exp.name} ({exp.model_type})
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-semibold uppercase text-slate-500 dark:text-slate-400 mb-1">
                    Registry Model Name
                  </label>
                  <Input
                    value={modelName}
                    onChange={(e) => setModelName(e.target.value)}
                    className="text-xs"
                    required
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold uppercase text-slate-500 dark:text-slate-400 mb-1">
                  Description (Optional)
                </label>
                <Input
                  value={modelDescription}
                  onChange={(e) => setModelDescription(e.target.value)}
                  placeholder="e.g. Production candidate Random Forest classifier"
                  className="text-xs"
                />
              </div>

              <Button type="submit" size="sm" disabled={registering} className="gap-2">
                <Box className="h-4 w-4" />
                <span>{registering ? "Registering Artifact..." : "Register Model"}</span>
              </Button>
            </form>
          )}
        </CardContent>
      </Card>

      {/* Model Registry List */}
      {models.length === 0 ? (
        <EmptyState
          icon={Box}
          title="No Models in Registry"
          description="Register completed machine learning experiments to publish versioned .joblib binaries for deployment and real-time prediction."
          phaseBadge="Phase 7 Registry"
        />
      ) : (
        <Card>
          <CardHeader>
            <CardTitle className="text-base font-semibold flex items-center justify-between">
              <span>Model Registry Catalog ({models.length})</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto border border-slate-200 dark:border-slate-800 rounded-lg">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-100 dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-400">
                  <tr>
                    <th className="p-3">Model Name</th>
                    <th className="p-3">Version</th>
                    <th className="p-3">Problem Type</th>
                    <th className="p-3">Model Type</th>
                    <th className="p-3">Artifact Size</th>
                    <th className="p-3">Registered Date</th>
                    <th className="p-3 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200 dark:divide-slate-800 font-mono text-slate-800 dark:text-slate-200">
                  {models.map((mod) => (
                    <tr key={mod.id} className="hover:bg-slate-50 dark:hover:bg-slate-900/50">
                      <td className="p-3 font-semibold text-indigo-400">{mod.name}</td>
                      <td className="p-3">
                        <Badge variant="outline" className="font-mono text-xs border-emerald-500 text-emerald-400">
                          {mod.version}
                        </Badge>
                      </td>
                      <td className="p-3 capitalize">{mod.problem_type}</td>
                      <td className="p-3 text-slate-400">{mod.model_type}</td>
                      <td className="p-3">{(mod.file_size / 1024).toFixed(1)} KB</td>
                      <td className="p-3 text-slate-500">{new Date(mod.created_at).toLocaleDateString()}</td>
                      <td className="p-3 text-right space-x-2">
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => openPredictDrawer(mod)}
                          className="gap-1 border-indigo-700 text-indigo-300 hover:bg-indigo-950"
                        >
                          <Play className="h-3 w-3" />
                          <span>Inference</span>
                        </Button>
                        <a
                          href={getModelDownloadUrl(mod.id)}
                          target="_blank"
                          rel="noreferrer"
                          download
                        >
                          <Button size="sm" variant="ghost" className="gap-1 text-slate-300">
                            <Download className="h-3 w-3" />
                            <span>Download</span>
                          </Button>
                        </a>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Real-time Inference Drawer Modal */}
      {activePredictModel && (
        <Card className="border-indigo-500/30 bg-slate-950">
          <CardHeader className="flex flex-row items-center justify-between">
            <div>
              <CardTitle className="text-base font-semibold flex items-center gap-2 text-indigo-400">
                <Sparkles className="h-4 w-4" />
                <span>Real-Time Inference: {activePredictModel.name} ({activePredictModel.version})</span>
              </CardTitle>
              <CardDescription>
                Provide input feature values to test real-time backend prediction.
              </CardDescription>
            </div>
            <Button
              size="sm"
              variant="ghost"
              onClick={() => setActivePredictModel(null)}
              className="text-slate-400"
            >
              Close
            </Button>
          </CardHeader>
          <CardContent className="space-y-4">
            <form onSubmit={handleRunPredict} className="space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
                {activePredictModel.feature_columns.map((col) => (
                  <div key={col}>
                    <label className="block text-[11px] font-mono uppercase text-slate-400 mb-1">
                      {col}
                    </label>
                    <Input
                      value={featureInputs[col] || ""}
                      onChange={(e) =>
                        setFeatureInputs({ ...featureInputs, [col]: e.target.value })
                      }
                      className="text-xs font-mono"
                      required
                    />
                  </div>
                ))}
              </div>

              <Button type="submit" size="sm" disabled={predicting} className="gap-2">
                <Play className="h-4 w-4" />
                <span>{predicting ? "Running Prediction..." : "Predict Vector"}</span>
              </Button>
            </form>

            {predictionResult && (
              <div className="p-4 rounded-lg bg-slate-900 border border-slate-800 space-y-2 font-mono text-xs">
                <h4 className="text-xs font-semibold text-emerald-400 uppercase">
                  Prediction Output
                </h4>
                <div className="p-3 rounded bg-slate-950 border border-slate-800 text-slate-200">
                  <p className="font-bold text-sm text-indigo-300">
                    Predicted Class / Value: {JSON.stringify(predictionResult.predictions)}
                  </p>
                  {predictionResult.probabilities && (
                    <p className="text-slate-400 text-xs mt-1">
                      Probabilities: {JSON.stringify(predictionResult.probabilities)}
                    </p>
                  )}
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}

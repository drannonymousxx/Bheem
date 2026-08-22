"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  FlaskConical,
  Play,
  Cpu,
  Layers,
  BarChart3,
  Sliders,
  Plus,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  XCircle,
  ArrowRight,
  Database,
  Check,
} from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { EmptyState } from "@/components/shared/empty-state";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import {
  fetchProjects,
  fetchProjectDatasets,
  fetchDatasetProfile,
  fetchProjectExperiments,
  createExperiment,
  runExperiment,
  Project,
  Dataset,
  ColumnProfile,
  Experiment,
} from "@/lib/api";

export default function ExperimentsPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<string>("");
  const [experiments, setExperiments] = useState<Experiment[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Modal State
  const [isModalOpen, setIsModalOpen] = useState<boolean>(false);
  const [step, setStep] = useState<number>(1);
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [selectedDatasetId, setSelectedDatasetId] = useState<string>("");
  const [columns, setColumns] = useState<ColumnProfile[]>([]);
  const [expName, setExpName] = useState<string>("");
  const [expDesc, setExpDesc] = useState<string>("");
  const [problemType, setProblemType] = useState<"classification" | "regression">("classification");
  const [targetColumn, setTargetColumn] = useState<string>("");
  const [featureColumns, setFeatureColumns] = useState<string[]>([]);
  const [modelType, setModelType] = useState<string>("logistic_regression");
  const [cParam, setCParam] = useState<number>(1.0);
  const [nEstimators, setNEstimators] = useState<number>(100);
  const [maxDepth, setMaxDepth] = useState<string>("");
  const [testSize, setTestSize] = useState<number>(0.20);
  const [randomState, setRandomState] = useState<number>(42);
  const [submitting, setSubmitting] = useState<boolean>(false);
  const [modalError, setModalError] = useState<string | null>(null);

  useEffect(() => {
    loadProjects();
  }, []);

  useEffect(() => {
    if (selectedProjectId) {
      loadExperiments(selectedProjectId);
      loadDatasets(selectedProjectId);
    }
  }, [selectedProjectId]);

  async function loadProjects() {
    try {
      const data = await fetchProjects();
      setProjects(data);
      if (data.length > 0) {
        setSelectedProjectId(data[0].id);
      } else {
        setLoading(false);
      }
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to load projects.");
      setLoading(false);
    }
  }

  async function loadExperiments(projId: string) {
    setLoading(true);
    setErrorMsg(null);
    try {
      const data = await fetchProjectExperiments(projId);
      setExperiments(data);
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to load experiments.");
    } finally {
      setLoading(false);
    }
  }

  async function loadDatasets(projId: string) {
    try {
      const data = await fetchProjectDatasets(projId);
      const readyOnly = data.filter((d) => d.status === "ready");
      setDatasets(readyOnly);
      if (readyOnly.length > 0) {
        setSelectedDatasetId(readyOnly[0].id);
        loadColumns(readyOnly[0].id);
      }
    } catch (err: any) {
      console.error("Failed to load datasets for project:", err);
    }
  }

  async function loadColumns(datasetId: string) {
    try {
      const profile = await fetchDatasetProfile(datasetId);
      setColumns(profile.columns);
      if (profile.columns.length > 0) {
        const defaultTarget = profile.columns[profile.columns.length - 1].name;
        setTargetColumn(defaultTarget);
        setFeatureColumns(profile.columns.map((c) => c.name).filter((n) => n !== defaultTarget));
      }
    } catch (err: any) {
      console.error("Failed to load dataset columns:", err);
    }
  }

  function handleDatasetChange(dsId: string) {
    setSelectedDatasetId(dsId);
    loadColumns(dsId);
  }

  function handleProblemTypeChange(type: "classification" | "regression") {
    setProblemType(type);
    setModelType(type === "classification" ? "logistic_regression" : "linear_regression");
  }

  function toggleFeature(colName: string) {
    if (colName === targetColumn) return;
    if (featureColumns.includes(colName)) {
      setFeatureColumns(featureColumns.filter((c) => c !== colName));
    } else {
      setFeatureColumns([...featureColumns, colName]);
    }
  }

  function handleTargetChange(newTarget: string) {
    setTargetColumn(newTarget);
    setFeatureColumns(featureColumns.filter((c) => c !== newTarget));
  }

  async function handleCreateAndRunExperiment() {
    if (!expName.trim()) {
      setModalError("Please enter an experiment name.");
      return;
    }
    if (!targetColumn) {
      setModalError("Please select a target prediction column.");
      return;
    }
    if (featureColumns.length === 0) {
      setModalError("Please select at least one feature column.");
      return;
    }

    setSubmitting(true);
    setModalError(null);

    try {
      const modelParams: Record<string, any> = {};
      if (modelType === "logistic_regression") {
        modelParams.C = cParam;
      } else if (modelType.includes("random_forest")) {
        modelParams.n_estimators = nEstimators;
        if (maxDepth.trim()) {
          modelParams.max_depth = parseInt(maxDepth, 10);
        }
      }

      // 1. Create Experiment
      const createdExp = await createExperiment(selectedProjectId, {
        dataset_id: selectedDatasetId,
        name: expName.trim(),
        description: expDesc.trim() || undefined,
        problem_type: problemType,
        target_column: targetColumn,
        feature_columns: featureColumns,
        model_type: modelType,
        model_parameters: modelParams,
        preprocessing_config: {
          test_size: testSize,
          random_state: randomState,
          averaging_strategy: "macro",
        },
      });

      // 2. Run Synchronously
      await runExperiment(createdExp.id);

      // Refresh
      await loadExperiments(selectedProjectId);
      setIsModalOpen(false);
      resetModal();
    } catch (err: any) {
      setModalError(err.message || "Failed to execute experiment run.");
    } finally {
      setSubmitting(false);
    }
  }

  function resetModal() {
    setStep(1);
    setExpName("");
    setExpDesc("");
    setModalError(null);
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Machine Learning Experiments Hub"
        description="Run, evaluate, and track supervised classification and regression experiments on datasets."
      >
        <div className="flex items-center gap-3">
          {projects.length > 0 && (
            <select
              value={selectedProjectId}
              onChange={(e) => setSelectedProjectId(e.target.value)}
              className="bg-slate-900 border border-slate-700 text-slate-200 text-xs rounded-md px-3 py-1.5 focus:outline-none focus:ring-1 focus:ring-indigo-500 font-mono"
            >
              {projects.map((p) => (
                <option key={p.id} value={p.id}>
                  Project: {p.name}
                </option>
              ))}
            </select>
          )}

          <Button
            size="sm"
            onClick={() => setIsModalOpen(true)}
            disabled={datasets.length === 0}
            className="gap-2 bg-indigo-600 hover:bg-indigo-500 text-white"
          >
            <Play className="h-4 w-4" />
            <span>Launch Experiment</span>
          </Button>
        </div>
      </PageHeader>

      {/* Algorithm Suite Banner */}
      <Card className="bg-slate-900/40 border-slate-800">
        <CardContent className="p-4 flex flex-wrap items-center justify-between gap-4 text-xs font-mono text-slate-400">
          <div className="flex items-center gap-2">
            <Cpu className="h-4 w-4 text-indigo-400" />
            <span>
              Supported Models: Logistic Regression, Random Forest Classifier, Linear Regression, Random Forest Regressor
            </span>
          </div>
          <Badge variant="outline" className="border-indigo-800 text-indigo-400">
            Phase 4 Scikit-Learn Engine
          </Badge>
        </CardContent>
      </Card>

      {/* No Datasets Warning */}
      {datasets.length === 0 && !loading && (
        <div className="p-4 bg-amber-500/10 border border-amber-500/30 rounded-lg text-amber-400 text-xs flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertCircle className="h-4 w-4" />
            <span>No ready datasets available in this project. Please upload a dataset first.</span>
          </div>
          <Link href="/datasets">
            <Button size="sm" variant="outline" className="border-amber-500/40 text-amber-300">
              Go to Datasets
            </Button>
          </Link>
        </div>
      )}

      {/* Experiments List */}
      {loading ? (
        <div className="p-12 text-center text-slate-400 flex flex-col items-center justify-center gap-3">
          <RefreshCw className="h-8 w-8 animate-spin text-indigo-400" />
          <p className="text-sm">Loading project experiments...</p>
        </div>
      ) : experiments.length === 0 ? (
        <EmptyState
          icon={FlaskConical}
          title="No Experiments Run Yet"
          description="Create and launch a machine-learning experiment. Evaluate real accuracy, F1, ROC-AUC, confusion matrices, or regression RMSE/R² scores."
          phaseBadge="Phase 4 Pipeline"
          action={
            <Button
              size="sm"
              onClick={() => setIsModalOpen(true)}
              disabled={datasets.length === 0}
              className="gap-2"
            >
              <Play className="h-4 w-4" />
              <span>Configure First Run</span>
            </Button>
          }
        />
      ) : (
        <div className="space-y-4">
          <div className="flex items-center justify-between text-xs text-slate-400 font-mono">
            <span>EXPERIMENT RUNS ({experiments.length})</span>
            <span>SORTED BY: RECENT</span>
          </div>

          <div className="grid grid-cols-1 gap-4">
            {experiments.map((exp) => (
              <Card key={exp.id} className="bg-slate-900/60 border-slate-800 hover:border-slate-700 transition-colors">
                <CardContent className="p-5 flex flex-col md:flex-row md:items-center justify-between gap-4">
                  <div className="space-y-1.5 flex-1">
                    <div className="flex items-center gap-3">
                      <Link href={`/experiments/${exp.id}`}>
                        <h4 className="font-semibold text-slate-100 hover:text-indigo-400 transition-colors text-base">
                          {exp.name}
                        </h4>
                      </Link>
                      <Badge
                        className={
                          exp.status === "completed"
                            ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/30"
                            : exp.status === "training"
                            ? "bg-amber-500/10 text-amber-400 border-amber-500/30 animate-pulse"
                            : exp.status === "failed"
                            ? "bg-rose-500/10 text-rose-400 border-rose-500/30"
                            : "bg-slate-800 text-slate-400"
                        }
                      >
                        {exp.status.toUpperCase()}
                      </Badge>
                      <Badge variant="outline" className="font-mono text-[10px] text-slate-400 border-slate-700">
                        {exp.problem_type.toUpperCase()}
                      </Badge>
                    </div>

                    <p className="text-xs text-slate-400">
                      Model: <span className="text-slate-200 font-mono">{exp.model_type}</span> | Target:{" "}
                      <span className="text-slate-200 font-mono">{exp.target_column}</span> | Features:{" "}
                      <span className="text-slate-200 font-mono">{exp.feature_columns.length} columns</span>
                    </p>
                  </div>

                  {/* Metric Summary Column */}
                  <div className="flex items-center gap-6 font-mono text-xs">
                    {exp.status === "completed" && exp.metrics ? (
                      exp.problem_type === "classification" ? (
                        <>
                          <div className="text-center">
                            <span className="text-[10px] text-slate-500 block">ACCURACY</span>
                            <span className="text-sm font-bold text-emerald-400">
                              {(exp.metrics.accuracy * 100).toFixed(1)}%
                            </span>
                          </div>
                          <div className="text-center">
                            <span className="text-[10px] text-slate-500 block">F1 SCORE</span>
                            <span className="text-sm font-bold text-indigo-400">
                              {exp.metrics.f1_score.toFixed(3)}
                            </span>
                          </div>
                          <div className="text-center">
                            <span className="text-[10px] text-slate-500 block">ROC-AUC</span>
                            <span className="text-sm font-bold text-purple-400">
                              {exp.metrics.roc_auc !== null && exp.metrics.roc_auc !== undefined
                                ? exp.metrics.roc_auc.toFixed(3)
                                : "N/A"}
                            </span>
                          </div>
                        </>
                      ) : (
                        <>
                          <div className="text-center">
                            <span className="text-[10px] text-slate-500 block">R² SCORE</span>
                            <span className="text-sm font-bold text-emerald-400">
                              {exp.metrics.r2_score.toFixed(3)}
                            </span>
                          </div>
                          <div className="text-center">
                            <span className="text-[10px] text-slate-500 block">RMSE</span>
                            <span className="text-sm font-bold text-indigo-400">
                              {exp.metrics.rmse.toLocaleString()}
                            </span>
                          </div>
                        </>
                      )
                    ) : exp.status === "failed" ? (
                      <span className="text-rose-400 text-xs truncate max-w-[200px]">
                        Error: {exp.error_message}
                      </span>
                    ) : (
                      <span className="text-slate-500 text-xs">Pending Execution</span>
                    )}

                    <Link href={`/experiments/${exp.id}`}>
                      <Button size="sm" variant="ghost" className="gap-1 text-slate-400 hover:text-white">
                        <span>Details</span>
                        <ArrowRight className="h-3.5 w-3.5" />
                      </Button>
                    </Link>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      )}

      {/* LAUNCH EXPERIMENT MODAL */}
      {isModalOpen && (
        <div className="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-xl max-w-xl w-full p-6 space-y-6 max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between border-b border-slate-800 pb-4">
              <div>
                <h3 className="text-lg font-bold text-slate-100 flex items-center gap-2">
                  <FlaskConical className="h-5 w-5 text-indigo-400" />
                  <span>Configure & Launch ML Experiment</span>
                </h3>
                <p className="text-xs text-slate-400 mt-0.5">Step {step} of 3</p>
              </div>
              <button
                onClick={() => setIsModalOpen(false)}
                className="text-slate-400 hover:text-white text-sm"
              >
                ✕
              </button>
            </div>

            {modalError && (
              <div className="p-3 bg-rose-500/10 border border-rose-500/30 rounded text-rose-400 text-xs flex items-center gap-2">
                <AlertCircle className="h-4 w-4 shrink-0" />
                <span>{modalError}</span>
              </div>
            )}

            {/* STEP 1: Basic Config */}
            {step === 1 && (
              <div className="space-y-4">
                <div>
                  <label className="text-xs text-slate-400 block mb-1">Select Dataset</label>
                  <select
                    value={selectedDatasetId}
                    onChange={(e) => handleDatasetChange(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 text-slate-200 text-xs rounded-md p-2.5 font-mono"
                  >
                    {datasets.map((d) => (
                      <option key={d.id} value={d.id}>
                        {d.name} ({d.original_filename} - {d.row_count.toLocaleString()} rows)
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="text-xs text-slate-400 block mb-1">Experiment Name</label>
                  <Input
                    placeholder="e.g. Churn Prediction Baseline v1"
                    value={expName}
                    onChange={(e) => setExpName(e.target.value)}
                  />
                </div>

                <div>
                  <label className="text-xs text-slate-400 block mb-1">Problem Type</label>
                  <div className="grid grid-cols-2 gap-3">
                    <button
                      type="button"
                      onClick={() => handleProblemTypeChange("classification")}
                      className={`p-3 rounded-lg border text-left text-xs transition-colors ${
                        problemType === "classification"
                          ? "bg-indigo-600/20 border-indigo-500 text-indigo-300 font-semibold"
                          : "bg-slate-950 border-slate-800 text-slate-400"
                      }`}
                    >
                      <div className="font-semibold text-slate-200">Classification</div>
                      <div className="text-[10px] text-slate-400 mt-0.5">Categorical / Class outcomes</div>
                    </button>
                    <button
                      type="button"
                      onClick={() => handleProblemTypeChange("regression")}
                      className={`p-3 rounded-lg border text-left text-xs transition-colors ${
                        problemType === "regression"
                          ? "bg-indigo-600/20 border-indigo-500 text-indigo-300 font-semibold"
                          : "bg-slate-950 border-slate-800 text-slate-400"
                      }`}
                    >
                      <div className="font-semibold text-slate-200">Regression</div>
                      <div className="text-[10px] text-slate-400 mt-0.5">Continuous numeric values</div>
                    </button>
                  </div>
                </div>

                <div className="flex justify-end pt-4">
                  <Button size="sm" onClick={() => setStep(2)} className="gap-2">
                    <span>Next: Features & Target</span>
                    <ArrowRight className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            )}

            {/* STEP 2: Target & Features Selection */}
            {step === 2 && (
              <div className="space-y-4">
                <div>
                  <label className="text-xs text-slate-400 block mb-1">Target Column (y)</label>
                  <select
                    value={targetColumn}
                    onChange={(e) => handleTargetChange(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 text-slate-200 text-xs rounded-md p-2.5 font-mono"
                  >
                    {columns.map((c) => (
                      <option key={c.name} value={c.name}>
                        {c.name} ({c.data_type})
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <div className="flex justify-between items-center mb-1">
                    <label className="text-xs text-slate-400">Feature Columns (X)</label>
                    <button
                      type="button"
                      onClick={() =>
                        setFeatureColumns(columns.map((c) => c.name).filter((n) => n !== targetColumn))
                      }
                      className="text-[10px] text-indigo-400 hover:underline"
                    >
                      Select All Available
                    </button>
                  </div>
                  <div className="max-h-48 overflow-y-auto bg-slate-950 border border-slate-800 rounded-md p-2 space-y-1">
                    {columns
                      .filter((c) => c.name !== targetColumn)
                      .map((c) => {
                        const isSelected = featureColumns.includes(c.name);
                        return (
                          <button
                            type="button"
                            key={c.name}
                            onClick={() => toggleFeature(c.name)}
                            className={`w-full flex items-center justify-between p-2 rounded text-xs text-left transition-colors font-mono ${
                              isSelected
                                ? "bg-indigo-600/20 text-indigo-300 font-semibold"
                                : "text-slate-400 hover:bg-slate-900"
                            }`}
                          >
                            <span>{c.name}</span>
                            <span className="text-[10px] text-slate-500">{c.data_type}</span>
                          </button>
                        );
                      })}
                  </div>
                </div>

                <div className="flex justify-between pt-4">
                  <Button size="sm" variant="ghost" onClick={() => setStep(1)}>
                    Back
                  </Button>
                  <Button size="sm" onClick={() => setStep(3)} className="gap-2">
                    <span>Next: Model & Params</span>
                    <ArrowRight className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            )}

            {/* STEP 3: Model & Hyperparameters */}
            {step === 3 && (
              <div className="space-y-4 text-xs">
                <div>
                  <label className="text-xs text-slate-400 block mb-1">Model Algorithm</label>
                  <select
                    value={modelType}
                    onChange={(e) => setModelType(e.target.value)}
                    className="w-full bg-slate-950 border border-slate-800 text-slate-200 text-xs rounded-md p-2.5 font-mono"
                  >
                    {problemType === "classification" ? (
                      <>
                        <option value="logistic_regression">Logistic Regression</option>
                        <option value="random_forest_classifier">Random Forest Classifier</option>
                      </>
                    ) : (
                      <>
                        <option value="linear_regression">Linear Regression</option>
                        <option value="random_forest_regressor">Random Forest Regressor</option>
                      </>
                    )}
                  </select>
                </div>

                {/* Hyperparameter Controls */}
                {modelType === "logistic_regression" && (
                  <div>
                    <label className="text-xs text-slate-400 block mb-1">Regularization (C)</label>
                    <Input
                      type="number"
                      step="0.1"
                      value={cParam}
                      onChange={(e) => setCParam(parseFloat(e.target.value))}
                    />
                  </div>
                )}

                {modelType.includes("random_forest") && (
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="text-xs text-slate-400 block mb-1">n_estimators</label>
                      <Input
                        type="number"
                        value={nEstimators}
                        onChange={(e) => setNEstimators(parseInt(e.target.value, 10))}
                      />
                    </div>
                    <div>
                      <label className="text-xs text-slate-400 block mb-1">max_depth (Optional)</label>
                      <Input
                        type="number"
                        placeholder="None"
                        value={maxDepth}
                        onChange={(e) => setMaxDepth(e.target.value)}
                      />
                    </div>
                  </div>
                )}

                <div className="grid grid-cols-2 gap-3 pt-2">
                  <div>
                    <label className="text-xs text-slate-400 block mb-1">Test Split Fraction</label>
                    <Input
                      type="number"
                      step="0.05"
                      min="0.05"
                      max="0.5"
                      value={testSize}
                      onChange={(e) => setTestSize(parseFloat(e.target.value))}
                    />
                  </div>
                  <div>
                    <label className="text-xs text-slate-400 block mb-1">Random Seed</label>
                    <Input
                      type="number"
                      value={randomState}
                      onChange={(e) => setRandomState(parseInt(e.target.value, 10))}
                    />
                  </div>
                </div>

                <div className="flex justify-between pt-4">
                  <Button size="sm" variant="ghost" onClick={() => setStep(2)}>
                    Back
                  </Button>

                  <Button
                    size="sm"
                    onClick={handleCreateAndRunExperiment}
                    disabled={submitting}
                    className="gap-2 bg-emerald-600 hover:bg-emerald-500 text-white"
                  >
                    {submitting ? (
                      <>
                        <RefreshCw className="h-4 w-4 animate-spin" />
                        <span>Training ML Model...</span>
                      </>
                    ) : (
                      <>
                        <Play className="h-4 w-4" />
                        <span>Create & Train Model</span>
                      </>
                    )}
                  </Button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

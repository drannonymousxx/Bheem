"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  Database,
  Upload,
  FileSpreadsheet,
  Plus,
  AlertCircle,
  CheckCircle2,
  XCircle,
  Trash2,
  ArrowRight,
  RefreshCw,
  FolderPlus,
  FileText,
} from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { EmptyState } from "@/components/shared/empty-state";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  fetchProjects,
  createProject,
  fetchProjectDatasets,
  uploadDataset,
  deleteDataset,
  Project,
  Dataset,
} from "@/lib/api";

export default function DatasetsPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<string>("");
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [loadingProjects, setLoadingProjects] = useState<boolean>(true);
  const [loadingDatasets, setLoadingDatasets] = useState<boolean>(false);

  // Upload modal state
  const [showUploadModal, setShowUploadModal] = useState<boolean>(false);
  const [showCreateProjectModal, setShowCreateProjectModal] = useState<boolean>(false);
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [customName, setCustomName] = useState<string>("");
  const [description, setDescription] = useState<string>("");
  const [uploading, setUploading] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  // New project state
  const [newProjectName, setNewProjectName] = useState<string>("");
  const [newProjectDesc, setNewProjectDesc] = useState<string>("");
  const [creatingProject, setCreatingProject] = useState<boolean>(false);

  // Delete state
  const [deletingId, setDeletingId] = useState<string | null>(null);

  // Load Projects on mount
  useEffect(() => {
    loadProjects();
  }, []);

  // Load Datasets when selected project changes
  useEffect(() => {
    if (selectedProjectId) {
      loadDatasets(selectedProjectId);
    } else {
      setDatasets([]);
    }
  }, [selectedProjectId]);

  async function loadProjects() {
    setLoadingProjects(true);
    setErrorMsg(null);
    try {
      const data = await fetchProjects();
      setProjects(data);
      if (data.length > 0) {
        setSelectedProjectId(data[0].id);
      }
    } catch (err: any) {
      setErrorMsg(`Failed to connect to backend: ${err.message}`);
    } finally {
      setLoadingProjects(false);
    }
  }

  async function loadDatasets(projectId: string) {
    setLoadingDatasets(true);
    try {
      const data = await fetchProjectDatasets(projectId);
      setDatasets(data);
    } catch (err: any) {
      setErrorMsg(`Failed to fetch datasets: ${err.message}`);
    } finally {
      setLoadingDatasets(false);
    }
  }

  async function handleCreateProject(e: React.FormEvent) {
    e.preventDefault();
    if (!newProjectName.trim()) return;
    setCreatingProject(true);
    setErrorMsg(null);
    try {
      const proj = await createProject(newProjectName.trim(), newProjectDesc.trim());
      setProjects((prev) => [proj, ...prev]);
      setSelectedProjectId(proj.id);
      setShowCreateProjectModal(false);
      setNewProjectName("");
      setNewProjectDesc("");
    } catch (err: any) {
      setErrorMsg(`Failed to create project: ${err.message}`);
    } finally {
      setCreatingProject(false);
    }
  }

  function handleFileSelect(e: React.ChangeEvent<HTMLInputElement>) {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      const ext = file.name.split(".").pop()?.toLowerCase();
      if (ext !== "csv" && ext !== "parquet") {
        setErrorMsg("Unsupported file format. Please select a .csv or .parquet file.");
        setUploadFile(null);
        return;
      }
      if (file.size > 100 * 1024 * 1024) {
        setErrorMsg("File exceeds 100 MB limit.");
        setUploadFile(null);
        return;
      }
      setErrorMsg(null);
      setUploadFile(file);
      if (!customName) {
        setCustomName(file.name.replace(/\.[^/.]+$/, ""));
      }
    }
  }

  async function handleUploadSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!uploadFile || !selectedProjectId) return;

    setUploading(true);
    setErrorMsg(null);
    setSuccessMsg(null);

    try {
      const created = await uploadDataset(
        selectedProjectId,
        uploadFile,
        customName.trim(),
        description.trim()
      );
      setSuccessMsg(`Dataset "${created.name}" uploaded and processed successfully!`);
      setShowUploadModal(false);
      setUploadFile(null);
      setCustomName("");
      setDescription("");
      loadDatasets(selectedProjectId);
    } catch (err: any) {
      setErrorMsg(`Upload failed: ${err.message}`);
    } finally {
      setUploading(false);
    }
  }

  async function handleDelete(datasetId: string) {
    if (!confirm("Are you sure you want to delete this dataset? Physical file and metadata will be permanently removed.")) {
      return;
    }
    setDeletingId(datasetId);
    try {
      await deleteDataset(datasetId);
      setDatasets((prev) => prev.filter((d) => d.id !== datasetId));
    } catch (err: any) {
      setErrorMsg(`Failed to delete dataset: ${err.message}`);
    } finally {
      setDeletingId(null);
    }
  }

  function formatBytes(bytes: number): string {
    if (bytes === 0) return "0 Bytes";
    const k = 1024;
    const sizes = ["Bytes", "KB", "MB", "GB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i];
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Dataset Management & Profiling Catalog"
        description="Upload and analyze your datasets (CSV, Parquet) with automated schema profiling."
      >
        <div className="flex items-center gap-3">
          {projects.length > 0 && (
            <Button
              onClick={() => setShowUploadModal(true)}
              size="sm"
              className="gap-2 bg-indigo-600 hover:bg-indigo-700 text-white"
            >
              <Upload className="h-4 w-4" />
              <span>Upload Dataset</span>
            </Button>
          )}
          <Button
            onClick={() => setShowCreateProjectModal(true)}
            size="sm"
            variant="outline"
            className="gap-2"
          >
            <FolderPlus className="h-4 w-4" />
            <span>New Project</span>
          </Button>
        </div>
      </PageHeader>

      {/* Global Alerts */}
      {errorMsg && (
        <div className="p-4 bg-rose-500/10 border border-rose-500/30 rounded-lg text-rose-400 text-sm flex items-center justify-between">
          <div className="flex items-center gap-2">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{errorMsg}</span>
          </div>
          <Button variant="ghost" size="sm" onClick={() => setErrorMsg(null)} className="h-6 w-6 p-0 text-rose-400">
            ×
          </Button>
        </div>
      )}

      {successMsg && (
        <div className="p-4 bg-emerald-500/10 border border-emerald-500/30 rounded-lg text-emerald-400 text-sm flex items-center justify-between">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="h-4 w-4 shrink-0" />
            <span>{successMsg}</span>
          </div>
          <Button variant="ghost" size="sm" onClick={() => setSuccessMsg(null)} className="h-6 w-6 p-0 text-emerald-400">
            ×
          </Button>
        </div>
      )}

      {/* Project Selector Bar */}
      {projects.length > 0 && (
        <Card className="bg-slate-900/60 border-slate-800">
          <CardContent className="p-4 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <span className="text-sm font-medium text-slate-400">Active Project:</span>
              <select
                value={selectedProjectId}
                onChange={(e) => setSelectedProjectId(e.target.value)}
                className="bg-slate-950 border border-slate-800 text-slate-200 text-sm rounded-lg px-3 py-1.5 focus:outline-none focus:border-indigo-500"
              >
                {projects.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name}
                  </option>
                ))}
              </select>
            </div>

            <Button
              variant="ghost"
              size="sm"
              onClick={() => selectedProjectId && loadDatasets(selectedProjectId)}
              disabled={loadingDatasets}
              className="gap-2 text-slate-400 hover:text-white"
            >
              <RefreshCw className={`h-4 w-4 ${loadingDatasets ? "animate-spin" : ""}`} />
              <span>Refresh</span>
            </Button>
          </CardContent>
        </Card>
      )}

      {/* Main Content Area */}
      {loadingProjects ? (
        <div className="p-12 text-center text-slate-400 flex flex-col items-center gap-2">
          <RefreshCw className="h-6 w-6 animate-spin text-indigo-400" />
          <span>Connecting to Bheem Backend & loading projects...</span>
        </div>
      ) : projects.length === 0 ? (
        <EmptyState
          icon={FolderPlus}
          title="No Projects Found"
          description="Create a project first before uploading datasets. Datasets must belong to a valid project."
          phaseBadge="Phase 3 Pipeline"
          action={
            <Button onClick={() => setShowCreateProjectModal(true)} size="sm" className="gap-2">
              <FolderPlus className="h-4 w-4" />
              <span>Create First Project</span>
            </Button>
          }
        />
      ) : loadingDatasets ? (
        <div className="p-12 text-center text-slate-400 flex flex-col items-center gap-2">
          <RefreshCw className="h-6 w-6 animate-spin text-indigo-400" />
          <span>Fetching datasets for project...</span>
        </div>
      ) : datasets.length === 0 ? (
        <EmptyState
          icon={Database}
          title="No Datasets Uploaded"
          description="Upload CSV or Parquet files to this project. Bheem will automatically profile schema, calculate data quality scores, and detect duplicate rows."
          phaseBadge="Phase 3 Pipeline"
          action={
            <Button onClick={() => setShowUploadModal(true)} size="sm" className="gap-2">
              <Upload className="h-4 w-4" />
              <span>Upload First Dataset</span>
            </Button>
          }
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {datasets.map((dataset) => {
            const summary = dataset.profile_summary;
            return (
              <Card key={dataset.id} className="bg-slate-900/60 border-slate-800 hover:border-slate-700 transition-all">
                <CardHeader className="pb-3">
                  <div className="flex items-start justify-between">
                    <div>
                      <CardTitle className="text-base text-slate-100 font-medium">
                        {dataset.name}
                      </CardTitle>
                      <CardDescription className="text-xs text-slate-400 mt-0.5 truncate max-w-[200px]">
                        {dataset.original_filename}
                      </CardDescription>
                    </div>
                    <Badge
                      className={
                        dataset.file_type === "csv"
                          ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20"
                          : "bg-purple-500/10 text-purple-400 border-purple-500/20"
                      }
                    >
                      {dataset.file_type.toUpperCase()}
                    </Badge>
                  </div>
                </CardHeader>
                <CardContent className="space-y-4 text-xs">
                  {/* Status & Quality Score */}
                  <div className="flex items-center justify-between p-2.5 bg-slate-950/60 rounded-lg border border-slate-800/80">
                    <div className="flex items-center gap-2">
                      <span className="text-slate-400">Status:</span>
                      {dataset.status === "ready" ? (
                        <Badge className="bg-emerald-500/10 text-emerald-400 border-emerald-500/30">
                          Ready
                        </Badge>
                      ) : dataset.status === "processing" ? (
                        <Badge className="bg-amber-500/10 text-amber-400 border-amber-500/30 animate-pulse">
                          Processing
                        </Badge>
                      ) : (
                        <Badge className="bg-rose-500/10 text-rose-400 border-rose-500/30">
                          Failed
                        </Badge>
                      )}
                    </div>

                    {summary && (
                      <div className="flex items-center gap-1.5 font-mono">
                        <span className="text-slate-400">Quality:</span>
                        <span
                          className={`font-semibold ${
                            summary.quality_score >= 90
                              ? "text-emerald-400"
                              : summary.quality_score >= 75
                              ? "text-indigo-400"
                              : summary.quality_score >= 50
                              ? "text-amber-400"
                              : "text-rose-400"
                          }`}
                        >
                          {summary.quality_score}/100
                        </span>
                      </div>
                    )}
                  </div>

                  {/* Dataset Stats */}
                  <div className="grid grid-cols-3 gap-2 text-center text-slate-300 font-mono">
                    <div className="p-2 bg-slate-950/40 rounded border border-slate-800/40">
                      <div className="text-[10px] text-slate-500">ROWS</div>
                      <div className="font-semibold text-slate-200">{dataset.row_count.toLocaleString()}</div>
                    </div>
                    <div className="p-2 bg-slate-950/40 rounded border border-slate-800/40">
                      <div className="text-[10px] text-slate-500">COLS</div>
                      <div className="font-semibold text-slate-200">{dataset.column_count}</div>
                    </div>
                    <div className="p-2 bg-slate-950/40 rounded border border-slate-800/40">
                      <div className="text-[10px] text-slate-500">SIZE</div>
                      <div className="font-semibold text-slate-200">{formatBytes(dataset.file_size)}</div>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="pt-2 flex items-center justify-between border-t border-slate-800/60">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => handleDelete(dataset.id)}
                      disabled={deletingId === dataset.id}
                      className="text-rose-400 hover:text-rose-300 hover:bg-rose-950/30 h-8 px-2"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </Button>

                    <Link href={`/datasets/${dataset.id}`}>
                      <Button size="sm" className="h-8 gap-1.5 text-xs bg-indigo-600/80 hover:bg-indigo-600">
                        <span>View Profile</span>
                        <ArrowRight className="h-3.5 w-3.5" />
                      </Button>
                    </Link>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>
      )}

      {/* Create Project Modal */}
      {showCreateProjectModal && (
        <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <Card className="w-full max-w-md bg-slate-900 border-slate-800 text-slate-100">
            <CardHeader>
              <CardTitle className="text-lg">Create New Project</CardTitle>
              <CardDescription className="text-xs text-slate-400">
                Projects act as workspace containers for datasets and ML models.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleCreateProject} className="space-y-4">
                <div>
                  <label className="text-xs font-medium text-slate-300">Project Name *</label>
                  <input
                    type="text"
                    required
                    value={newProjectName}
                    onChange={(e) => setNewProjectName(e.target.value)}
                    placeholder="e.g. Churn Analytics 2026"
                    className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
                  />
                </div>
                <div>
                  <label className="text-xs font-medium text-slate-300">Description</label>
                  <textarea
                    rows={3}
                    value={newProjectDesc}
                    onChange={(e) => setNewProjectDesc(e.target.value)}
                    placeholder="Optional project description..."
                    className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
                  />
                </div>
                <div className="flex justify-end gap-2 pt-2">
                  <Button
                    type="button"
                    variant="ghost"
                    size="sm"
                    onClick={() => setShowCreateProjectModal(false)}
                  >
                    Cancel
                  </Button>
                  <Button
                    type="submit"
                    size="sm"
                    disabled={creatingProject}
                    className="bg-indigo-600 hover:bg-indigo-700 text-white"
                  >
                    {creatingProject ? "Creating..." : "Create Project"}
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Upload Dataset Modal */}
      {showUploadModal && (
        <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <Card className="w-full max-w-lg bg-slate-900 border-slate-800 text-slate-100">
            <CardHeader>
              <CardTitle className="text-lg flex items-center gap-2">
                <Upload className="h-5 w-5 text-indigo-400" />
                <span>Upload Dataset to Project</span>
              </CardTitle>
              <CardDescription className="text-xs text-slate-400">
                Upload CSV or Parquet file (max 100 MB). Profiling runs automatically on upload.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleUploadSubmit} className="space-y-4">
                {/* File Dropzone */}
                <div>
                  <label className="text-xs font-medium text-slate-300">Select File (.csv or .parquet) *</label>
                  <div className="mt-1 border-2 border-dashed border-slate-700 hover:border-indigo-500/50 bg-slate-950 rounded-lg p-6 text-center cursor-pointer relative transition-colors">
                    <input
                      type="file"
                      accept=".csv,.parquet"
                      onChange={handleFileSelect}
                      className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                    />
                    <FileSpreadsheet className="h-8 w-8 mx-auto text-indigo-400 mb-2" />
                    {uploadFile ? (
                      <div>
                        <p className="text-sm font-semibold text-slate-200">{uploadFile.name}</p>
                        <p className="text-xs text-slate-400 mt-1">{formatBytes(uploadFile.size)}</p>
                      </div>
                    ) : (
                      <div>
                        <p className="text-sm text-slate-300">Drag and drop file here or click to browse</p>
                        <p className="text-xs text-slate-500 mt-1">Supports CSV, TSV, Parquet up to 100MB</p>
                      </div>
                    )}
                  </div>
                </div>

                <div>
                  <label className="text-xs font-medium text-slate-300">Dataset Display Name</label>
                  <input
                    type="text"
                    value={customName}
                    onChange={(e) => setCustomName(e.target.value)}
                    placeholder="e.g. Customer Churn V1"
                    className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
                  />
                </div>

                <div>
                  <label className="text-xs font-medium text-slate-300">Description</label>
                  <textarea
                    rows={2}
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    placeholder="Optional description..."
                    className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
                  />
                </div>

                <div className="flex justify-end gap-2 pt-2">
                  <Button
                    type="button"
                    variant="ghost"
                    size="sm"
                    onClick={() => {
                      setShowUploadModal(false);
                      setUploadFile(null);
                    }}
                  >
                    Cancel
                  </Button>
                  <Button
                    type="submit"
                    size="sm"
                    disabled={!uploadFile || uploading}
                    className="bg-indigo-600 hover:bg-indigo-700 text-white gap-2"
                  >
                    {uploading ? (
                      <>
                        <RefreshCw className="h-4 w-4 animate-spin" />
                        <span>Uploading & Profiling...</span>
                      </>
                    ) : (
                      <>
                        <Upload className="h-4 w-4" />
                        <span>Upload & Profile</span>
                      </>
                    )}
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}

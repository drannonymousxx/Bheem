"use client";

import React, { useState, useEffect, use } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import {
  Database,
  ArrowLeft,
  FileSpreadsheet,
  AlertTriangle,
  CheckCircle2,
  XCircle,
  AlertCircle,
  BarChart3,
  Table as TableIcon,
  ShieldCheck,
  Trash2,
  RefreshCw,
  Info,
} from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  fetchDataset,
  fetchDatasetProfile,
  deleteDataset,
  Dataset,
  DatasetProfileResponse,
} from "@/lib/api";

export default function DatasetDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const resolvedParams = use(params);
  const datasetId = resolvedParams.id;
  const router = useRouter();

  const [dataset, setDataset] = useState<Dataset | null>(null);
  const [profile, setProfile] = useState<DatasetProfileResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<"overview" | "columns" | "quality" | "statistics">("overview");

  useEffect(() => {
    if (datasetId) {
      loadData(datasetId);
    }
  }, [datasetId]);

  async function loadData(id: string) {
    setLoading(true);
    setErrorMsg(null);
    try {
      const datasetData = await fetchDataset(id);
      setDataset(datasetData);

      if (datasetData.status === "ready") {
        const profileData = await fetchDatasetProfile(id);
        setProfile(profileData);
      }
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to load dataset profile.");
    } finally {
      setLoading(false);
    }
  }

  function formatBytes(bytes: number): string {
    if (!bytes) return "0 Bytes";
    const k = 1024;
    const sizes = ["Bytes", "KB", "MB", "GB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i];
  }

  if (loading) {
    return (
      <div className="p-12 text-center text-slate-400 flex flex-col items-center justify-center gap-3">
        <RefreshCw className="h-8 w-8 animate-spin text-indigo-400" />
        <p className="text-sm">Loading dataset schema profiling analysis...</p>
      </div>
    );
  }

  if (errorMsg || !dataset) {
    return (
      <div className="space-y-6">
        <Link href="/datasets">
          <Button variant="ghost" size="sm" className="gap-2 text-slate-400 hover:text-white">
            <ArrowLeft className="h-4 w-4" />
            <span>Back to Datasets</span>
          </Button>
        </Link>
        <div className="p-6 bg-rose-500/10 border border-rose-500/30 rounded-lg text-rose-400 text-sm flex items-center gap-3">
          <AlertCircle className="h-5 w-5 shrink-0" />
          <span>{errorMsg || "Dataset not found."}</span>
        </div>
      </div>
    );
  }

  const summary = profile?.summary || dataset.profile_summary;

  return (
    <div className="space-y-6">
      {/* Header Bar */}
      <div className="flex items-center justify-between">
        <Link href="/datasets">
          <Button variant="ghost" size="sm" className="gap-2 text-slate-400 hover:text-white">
            <ArrowLeft className="h-4 w-4" />
            <span>Back to Catalog</span>
          </Button>
        </Link>

        <div className="flex items-center gap-2">
          <Badge
            className={
              dataset.file_type === "csv"
                ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20"
                : "bg-purple-500/10 text-purple-400 border-purple-500/20"
            }
          >
            {dataset.file_type.toUpperCase()}
          </Badge>
          <Badge
            className={
              dataset.status === "ready"
                ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/30"
                : dataset.status === "processing"
                ? "bg-amber-500/10 text-amber-400 border-amber-500/30"
                : "bg-rose-500/10 text-rose-400 border-rose-500/30"
            }
          >
            {dataset.status.toUpperCase()}
          </Badge>
        </div>
      </div>

      <PageHeader
        title={dataset.name}
        description={dataset.description || `Original File: ${dataset.original_filename}`}
      />

      {/* Dataset Status Banner if Failed */}
      {dataset.status === "failed" && (
        <div className="p-4 bg-rose-500/10 border border-rose-500/30 rounded-lg text-rose-400 text-sm space-y-1">
          <div className="flex items-center gap-2 font-semibold">
            <XCircle className="h-4 w-4" />
            <span>Dataset Validation/Profiling Failed</span>
          </div>
          <p className="text-xs text-rose-300/80">{dataset.error_message}</p>
        </div>
      )}

      {/* Key Metric Summary Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <Card className="bg-slate-900/60 border-slate-800">
          <CardContent className="p-4 text-center">
            <span className="text-[10px] text-slate-500 font-mono">TOTAL ROWS</span>
            <p className="text-xl font-bold text-slate-100 font-mono mt-1">
              {dataset.row_count.toLocaleString()}
            </p>
          </CardContent>
        </Card>

        <Card className="bg-slate-900/60 border-slate-800">
          <CardContent className="p-4 text-center">
            <span className="text-[10px] text-slate-500 font-mono">COLUMNS</span>
            <p className="text-xl font-bold text-slate-100 font-mono mt-1">
              {dataset.column_count}
            </p>
          </CardContent>
        </Card>

        <Card className="bg-slate-900/60 border-slate-800">
          <CardContent className="p-4 text-center">
            <span className="text-[10px] text-slate-500 font-mono">FILE SIZE</span>
            <p className="text-xl font-bold text-slate-100 font-mono mt-1">
              {formatBytes(dataset.file_size)}
            </p>
          </CardContent>
        </Card>

        <Card className="bg-slate-900/60 border-slate-800">
          <CardContent className="p-4 text-center">
            <span className="text-[10px] text-slate-500 font-mono">DATA QUALITY SCORE</span>
            {summary ? (
              <p
                className={`text-xl font-bold font-mono mt-1 ${
                  summary.quality_score >= 90
                    ? "text-emerald-400"
                    : summary.quality_score >= 75
                    ? "text-indigo-400"
                    : summary.quality_score >= 50
                    ? "text-amber-400"
                    : "text-rose-400"
                }`}
              >
                {summary.quality_score}/100 ({summary.quality_rating})
              </p>
            ) : (
              <p className="text-sm text-slate-500 mt-1">N/A</p>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Sub Navigation Tabs */}
      <div className="flex border-b border-slate-800 gap-6 text-sm">
        <button
          onClick={() => setActiveTab("overview")}
          className={`pb-3 font-medium transition-colors border-b-2 ${
            activeTab === "overview"
              ? "border-indigo-500 text-indigo-400"
              : "border-transparent text-slate-400 hover:text-slate-200"
          }`}
        >
          Overview
        </button>
        <button
          onClick={() => setActiveTab("columns")}
          className={`pb-3 font-medium transition-colors border-b-2 ${
            activeTab === "columns"
              ? "border-indigo-500 text-indigo-400"
              : "border-transparent text-slate-400 hover:text-slate-200"
          }`}
        >
          Columns Schema ({profile?.columns.length || dataset.column_count})
        </button>
        <button
          onClick={() => setActiveTab("quality")}
          className={`pb-3 font-medium transition-colors border-b-2 ${
            activeTab === "quality"
              ? "border-indigo-500 text-indigo-400"
              : "border-transparent text-slate-400 hover:text-slate-200"
          }`}
        >
          Quality Insights ({summary?.issues.length || 0})
        </button>
        <button
          onClick={() => setActiveTab("statistics")}
          className={`pb-3 font-medium transition-colors border-b-2 ${
            activeTab === "statistics"
              ? "border-indigo-500 text-indigo-400"
              : "border-transparent text-slate-400 hover:text-slate-200"
          }`}
        >
          Numeric & Categorical Statistics
        </button>
      </div>

      {/* TAB CONTENT: Overview */}
      {activeTab === "overview" && summary && (
        <div className="space-y-6">
          <Card className="bg-slate-900/60 border-slate-800">
            <CardHeader>
              <CardTitle className="text-sm text-slate-200 flex items-center gap-2">
                <ShieldCheck className="h-4 w-4 text-indigo-400" />
                <span>Deterministic Data Quality Breakdown</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4 text-xs text-slate-300">
              {/* Quality Bar */}
              <div>
                <div className="flex justify-between mb-1 text-xs">
                  <span className="text-slate-400">Score Rating: {summary.quality_rating}</span>
                  <span className="font-mono text-indigo-400">{summary.quality_score}%</span>
                </div>
                <div className="w-full bg-slate-950 rounded-full h-2.5 border border-slate-800">
                  <div
                    className={`h-2.5 rounded-full ${
                      summary.quality_score >= 90
                        ? "bg-emerald-500"
                        : summary.quality_score >= 75
                        ? "bg-indigo-500"
                        : summary.quality_score >= 50
                        ? "bg-amber-500"
                        : "bg-rose-500"
                    }`}
                    style={{ width: `${summary.quality_score}%` }}
                  ></div>
                </div>
              </div>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-3 pt-2 font-mono">
                <div className="p-3 bg-slate-950/60 rounded border border-slate-800">
                  <span className="text-slate-500 text-[10px]">DUPLICATE ROWS</span>
                  <p className="text-sm font-semibold text-slate-200 mt-1">
                    {summary.duplicate_rows} ({summary.duplicate_percentage}%)
                  </p>
                </div>
                <div className="p-3 bg-slate-950/60 rounded border border-slate-800">
                  <span className="text-slate-500 text-[10px]">TOTAL NULL CELLS</span>
                  <p className="text-sm font-semibold text-slate-200 mt-1">
                    {summary.total_missing_cells} ({summary.missing_percentage}%)
                  </p>
                </div>
                <div className="p-3 bg-slate-950/60 rounded border border-slate-800">
                  <span className="text-slate-500 text-[10px]">ISSUES DETECTED</span>
                  <p className="text-sm font-semibold text-amber-400 mt-1">
                    {summary.issues.length}
                  </p>
                </div>
                <div className="p-3 bg-slate-950/60 rounded border border-slate-800">
                  <span className="text-slate-500 text-[10px]">WARNINGS</span>
                  <p className="text-sm font-semibold text-slate-300 mt-1">
                    {summary.warnings.length}
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* TAB CONTENT: Columns Schema */}
      {activeTab === "columns" && profile && (
        <Card className="bg-slate-900/60 border-slate-800 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-slate-300">
              <thead className="bg-slate-950 text-slate-400 uppercase font-mono text-[10px] border-b border-slate-800">
                <tr>
                  <th className="p-3">Column Name</th>
                  <th className="p-3">Data Type</th>
                  <th className="p-3">Missing Count</th>
                  <th className="p-3">Missing %</th>
                  <th className="p-3">Unique Count</th>
                  <th className="p-3">Unique %</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-mono">
                {profile.columns.map((col) => (
                  <tr key={col.name} className="hover:bg-slate-800/40">
                    <td className="p-3 font-semibold text-slate-200">{col.name}</td>
                    <td className="p-3">
                      <Badge
                        className={
                          col.data_type === "numeric"
                            ? "bg-indigo-500/10 text-indigo-400 border-indigo-500/20"
                            : "bg-purple-500/10 text-purple-400 border-purple-500/20"
                        }
                      >
                        {col.data_type}
                      </Badge>
                    </td>
                    <td className="p-3">{col.missing_count}</td>
                    <td className="p-3">{col.missing_percentage}%</td>
                    <td className="p-3">{col.unique_count}</td>
                    <td className="p-3">{col.unique_percentage}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      {/* TAB CONTENT: Quality Insights */}
      {activeTab === "quality" && summary && (
        <Card className="bg-slate-900/60 border-slate-800">
          <CardHeader>
            <CardTitle className="text-sm text-slate-200">Detected Data Quality Issues</CardTitle>
            <CardDescription className="text-xs text-slate-400">
              Deterministic rule engine detections for constant columns, duplicate rows, and high null values.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-3 text-xs">
            {summary.issues.length === 0 ? (
              <div className="p-4 bg-emerald-500/10 border border-emerald-500/20 rounded-lg text-emerald-400 flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4" />
                <span>No data quality issues detected! Dataset schema is clean.</span>
              </div>
            ) : (
              summary.issues.map((issue, idx) => (
                <div
                  key={idx}
                  className={`p-3 rounded-lg border flex items-start gap-3 ${
                    issue.severity === "error"
                      ? "bg-rose-500/10 border-rose-500/30 text-rose-300"
                      : "bg-amber-500/10 border-amber-500/30 text-amber-300"
                  }`}
                >
                  <AlertTriangle className="h-4 w-4 shrink-0 mt-0.5" />
                  <div>
                    <div className="font-semibold">{issue.message}</div>
                    <div className="text-[10px] text-slate-400 mt-0.5">Location: {issue.location}</div>
                  </div>
                </div>
              ))
            )}

            {summary.warnings.length > 0 && (
              <div className="pt-3 border-t border-slate-800 space-y-2">
                <h5 className="text-xs font-semibold text-slate-400">Warnings:</h5>
                {summary.warnings.map((w, idx) => (
                  <div key={idx} className="text-xs text-slate-300 flex items-center gap-2">
                    <Info className="h-3.5 w-3.5 text-indigo-400" />
                    <span>{w}</span>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* TAB CONTENT: Numeric & Categorical Statistics */}
      {activeTab === "statistics" && profile && (
        <div className="space-y-6">
          {/* Numeric Stats */}
          <Card className="bg-slate-900/60 border-slate-800 overflow-hidden">
            <CardHeader>
              <CardTitle className="text-sm text-slate-200">Numeric Columns Summary Statistics</CardTitle>
            </CardHeader>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs text-slate-300">
                <thead className="bg-slate-950 text-slate-400 uppercase font-mono text-[10px] border-b border-slate-800">
                  <tr>
                    <th className="p-3">Column Name</th>
                    <th className="p-3">Min</th>
                    <th className="p-3">Max</th>
                    <th className="p-3">Mean</th>
                    <th className="p-3">Median</th>
                    <th className="p-3">Std Dev</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 font-mono">
                  {profile.columns
                    .filter((c) => c.numeric_stats)
                    .map((col) => (
                      <tr key={col.name} className="hover:bg-slate-800/40">
                        <td className="p-3 font-semibold text-slate-200">{col.name}</td>
                        <td className="p-3">{col.numeric_stats?.min ?? "N/A"}</td>
                        <td className="p-3">{col.numeric_stats?.max ?? "N/A"}</td>
                        <td className="p-3">{col.numeric_stats?.mean ?? "N/A"}</td>
                        <td className="p-3">{col.numeric_stats?.median ?? "N/A"}</td>
                        <td className="p-3">{col.numeric_stats?.std ?? "N/A"}</td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          </Card>

          {/* Categorical Top Values */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {profile.columns
              .filter((c) => c.top_values && c.top_values.length > 0)
              .map((col) => (
                <Card key={col.name} className="bg-slate-900/60 border-slate-800">
                  <CardHeader className="py-3">
                    <CardTitle className="text-xs text-slate-200 font-mono">
                      Categorical Frequencies: {col.name}
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="p-3 pt-0 text-xs">
                    <div className="space-y-1.5 font-mono">
                      {col.top_values?.map((tv, idx) => (
                        <div key={idx} className="flex justify-between items-center p-1.5 bg-slate-950/60 rounded">
                          <span className="text-slate-300 truncate max-w-[200px]">{tv.value}</span>
                          <span className="text-indigo-400 font-semibold">{tv.count.toLocaleString()}</span>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              ))}
          </div>
        </div>
      )}
    </div>
  );
}

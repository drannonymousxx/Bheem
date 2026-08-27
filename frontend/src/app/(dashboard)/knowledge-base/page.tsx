"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  BookOpen,
  Plus,
  FileText,
  Layers,
  UploadCloud,
  Trash2,
  Eye,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  Database,
  FileCode,
  FileCheck,
} from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { EmptyState } from "@/components/shared/empty-state";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import {
  fetchProjects,
  fetchProjectDocuments,
  uploadDocument,
  deleteDocument,
  fetchVectorDbHealth,
  Project,
  KBDocument,
} from "@/lib/api";

export default function KnowledgeBasePage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<string>("");
  const [documents, setDocuments] = useState<KBDocument[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [qdrantStatus, setQdrantStatus] = useState<string>("checking");

  // Modal State
  const [isModalOpen, setIsModalOpen] = useState<boolean>(false);
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [documentName, setDocumentName] = useState<string>("");
  const [documentDescription, setDocumentDescription] = useState<string>("");
  const [isUploading, setIsUploading] = useState<boolean>(false);
  const [uploadError, setUploadError] = useState<string | null>(null);

  // Load Projects & Qdrant Health on Mount
  useEffect(() => {
    async function init() {
      try {
        setLoading(true);
        const [projectList, qdrantHealth] = await Promise.all([
          fetchProjects().catch(() => []),
          fetchVectorDbHealth().catch(() => ({ status: "unavailable", service: "qdrant" })),
        ]);

        setProjects(projectList);
        setQdrantStatus(qdrantHealth.status === "healthy" ? "healthy" : "degraded");

        if (projectList.length > 0) {
          setSelectedProjectId(projectList[0].id);
        }
      } catch (err: any) {
        setError(err.message || "Failed to initialize Knowledge Base");
      } finally {
        setLoading(false);
      }
    }
    init();
  }, []);

  // Fetch Documents when Selected Project Changes
  useEffect(() => {
    if (!selectedProjectId) return;
    loadDocuments(selectedProjectId);
  }, [selectedProjectId]);

  async function loadDocuments(projectId: string) {
    try {
      setLoading(true);
      setError(null);
      const docs = await fetchProjectDocuments(projectId);
      setDocuments(docs);
    } catch (err: any) {
      setError(err.message || "Failed to load project documents");
    } finally {
      setLoading(false);
    }
  }

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      setUploadFile(file);
      if (!documentName) {
        setDocumentName(file.name.replace(/\.[^/.]+$/, ""));
      }
    }
  };

  const handleUploadSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!uploadFile || !selectedProjectId) return;

    try {
      setIsUploading(true);
      setUploadError(null);
      await uploadDocument(selectedProjectId, uploadFile, documentName, documentDescription);
      
      setIsModalOpen(false);
      setUploadFile(null);
      setDocumentName("");
      setDocumentDescription("");
      loadDocuments(selectedProjectId);
    } catch (err: any) {
      setUploadError(err.message || "Document upload failed");
    } finally {
      setIsUploading(false);
    }
  };

  const handleDelete = async (docId: string) => {
    if (!confirm("Are you sure you want to delete this document and all indexed vectors?")) return;
    try {
      await deleteDocument(docId);
      setDocuments((prev) => prev.filter((d) => d.id !== docId));
    } catch (err: any) {
      alert(`Delete failed: ${err.message}`);
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const getStatusBadge = (status: string, errorMsg?: string) => {
    switch (status) {
      case "ready":
        return <Badge className="bg-emerald-500/10 text-emerald-400 border-emerald-500/30">Ready</Badge>;
      case "indexing":
        return <Badge className="bg-purple-500/10 text-purple-400 border-purple-500/30 animate-pulse">Indexing Qdrant</Badge>;
      case "processing":
        return <Badge className="bg-blue-500/10 text-blue-400 border-blue-500/30 animate-pulse">Extracting Text</Badge>;
      case "uploaded":
        return <Badge className="bg-amber-500/10 text-amber-400 border-amber-500/30">Uploaded</Badge>;
      case "failed":
        return (
          <Badge className="bg-red-500/10 text-red-400 border-red-500/30 cursor-help" title={errorMsg}>
            Failed
          </Badge>
        );
      default:
        return <Badge variant="outline">{status}</Badge>;
    }
  };

  const getTypeBadge = (type: string) => {
    const t = type.toLowerCase();
    if (t === "pdf") return <Badge variant="outline" className="border-red-500/40 text-red-400">PDF</Badge>;
    if (t === "docx") return <Badge variant="outline" className="border-blue-500/40 text-blue-400">DOCX</Badge>;
    if (t === "md") return <Badge variant="outline" className="border-purple-500/40 text-purple-400">MD</Badge>;
    return <Badge variant="outline" className="border-slate-500/40 text-slate-300">TXT</Badge>;
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Knowledge Base Hub"
        description="Ingest, chunk, embed, and index documents for project-level vector retrieval."
      >
        <div className="flex items-center gap-3">
          {projects.length > 0 && (
            <select
              value={selectedProjectId}
              onChange={(e) => setSelectedProjectId(e.target.value)}
              className="bg-slate-900 border border-slate-800 rounded-md px-3 py-1.5 text-sm text-slate-200 focus:outline-none focus:ring-2 focus:ring-cyan-500"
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
            className="gap-2 bg-cyan-600 hover:bg-cyan-500 text-white"
            onClick={() => setIsModalOpen(true)}
            disabled={!selectedProjectId}
          >
            <UploadCloud className="h-4 w-4" />
            <span>Upload Document</span>
          </Button>
        </div>
      </PageHeader>

      {/* Vector Database Health Banner */}
      <Card className="bg-slate-900/40 border-slate-800">
        <CardContent className="p-4 flex flex-wrap items-center justify-between gap-4 text-xs font-mono">
          <div className="flex items-center gap-3">
            <Database className="h-4 w-4 text-purple-400" />
            <span className="text-slate-300">Vector Store: Qdrant Docker (Port 6333)</span>
            <span className="text-slate-500">|</span>
            <span className="text-slate-400">Model: all-MiniLM-L6-v2 (384d Cosine)</span>
          </div>
          <div className="flex items-center gap-2">
            {qdrantStatus === "healthy" ? (
              <Badge className="bg-emerald-500/10 text-emerald-400 border-emerald-500/30 gap-1.5">
                <CheckCircle2 className="h-3 w-3" /> Qdrant Connected
              </Badge>
            ) : (
              <Badge className="bg-amber-500/10 text-amber-400 border-amber-500/30 gap-1.5">
                <AlertCircle className="h-3 w-3" /> Qdrant Connecting...
              </Badge>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Error Alert */}
      {error && (
        <div className="p-4 bg-red-500/10 border border-red-500/20 rounded-lg text-sm text-red-400 flex items-center justify-between">
          <span>{error}</span>
          <Button size="sm" variant="ghost" onClick={() => loadDocuments(selectedProjectId)}>
            <RefreshCw className="h-4 w-4" />
          </Button>
        </div>
      )}

      {/* Document List */}
      {loading ? (
        <div className="p-12 text-center text-slate-400 text-sm animate-pulse">
          Loading knowledge base documents...
        </div>
      ) : documents.length === 0 ? (
        <EmptyState
          icon={BookOpen}
          title="No Documents Ingested"
          description="Upload PDF, DOCX, TXT, or Markdown documents to chunk, embed, and index them into Qdrant for RAG context."
          phaseBadge="Phase 5 Vector Foundation"
          action={
            <Button
              size="sm"
              className="gap-2 bg-cyan-600 hover:bg-cyan-500 text-white"
              onClick={() => setIsModalOpen(true)}
              disabled={!selectedProjectId}
            >
              <UploadCloud className="h-4 w-4" />
              <span>Upload First Document</span>
            </Button>
          }
        />
      ) : (
        <Card className="bg-slate-900/30 border-slate-800">
          <CardHeader>
            <CardTitle className="text-base text-slate-100 flex items-center gap-2">
              <FileCheck className="h-5 w-5 text-cyan-400" />
              Ingested Documents ({documents.length})
            </CardTitle>
            <CardDescription className="text-slate-400 text-xs">
              Manage documents, inspect chunk boundaries, and verify Qdrant vector status.
            </CardDescription>
          </CardHeader>
          <CardContent className="p-0">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm text-slate-300">
                <thead className="bg-slate-950/60 text-xs text-slate-400 uppercase font-mono border-b border-slate-800">
                  <tr>
                    <th className="px-4 py-3">Document</th>
                    <th className="px-4 py-3">Type</th>
                    <th className="px-4 py-3">Size</th>
                    <th className="px-4 py-3">Pages / Chunks</th>
                    <th className="px-4 py-3">Status</th>
                    <th className="px-4 py-3">Uploaded</th>
                    <th className="px-4 py-3 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {documents.map((doc) => (
                    <tr key={doc.id} className="hover:bg-slate-800/30 transition-colors">
                      <td className="px-4 py-3">
                        <div className="font-medium text-slate-200">{doc.name}</div>
                        <div className="text-xs text-slate-500 font-mono">{doc.original_filename}</div>
                      </td>
                      <td className="px-4 py-3">{getTypeBadge(doc.file_type)}</td>
                      <td className="px-4 py-3 font-mono text-xs text-slate-400">{formatFileSize(doc.file_size)}</td>
                      <td className="px-4 py-3 font-mono text-xs text-slate-300">
                        {doc.page_count} {doc.page_count === 1 ? "page" : "pages"} / {doc.chunk_count} chunks
                      </td>
                      <td className="px-4 py-3">{getStatusBadge(doc.status, doc.error_message)}</td>
                      <td className="px-4 py-3 text-xs text-slate-400 font-mono">
                        {new Date(doc.created_at).toLocaleDateString()}
                      </td>
                      <td className="px-4 py-3 text-right">
                        <div className="flex items-center justify-end gap-2">
                          <Link href={`/knowledge-base/${doc.id}`}>
                            <Button size="sm" variant="ghost" className="h-8 px-2 text-cyan-400 hover:text-cyan-300">
                              <Eye className="h-4 w-4 mr-1" />
                              <span>Chunks</span>
                            </Button>
                          </Link>
                          <Button
                            size="sm"
                            variant="ghost"
                            className="h-8 px-2 text-red-400 hover:text-red-300 hover:bg-red-500/10"
                            onClick={() => handleDelete(doc.id)}
                          >
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Document Upload Modal */}
      {isModalOpen && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
          <Card className="w-full max-w-lg bg-slate-900 border-slate-800 shadow-2xl">
            <CardHeader>
              <CardTitle className="text-lg text-slate-100 flex items-center gap-2">
                <UploadCloud className="h-5 w-5 text-cyan-400" />
                Upload Document to Knowledge Base
              </CardTitle>
              <CardDescription className="text-xs text-slate-400">
                Upload PDF, DOCX, TXT, or Markdown documents (max 25MB).
              </CardDescription>
            </CardHeader>
            <form onSubmit={handleUploadSubmit}>
              <CardContent className="space-y-4">
                {uploadError && (
                  <div className="p-3 bg-red-500/10 border border-red-500/20 rounded text-xs text-red-400">
                    {uploadError}
                  </div>
                )}

                {/* File Drop Area */}
                <div className="border-2 border-dashed border-slate-700 hover:border-cyan-500/50 rounded-lg p-6 text-center transition-colors">
                  <input
                    type="file"
                    id="file-upload"
                    accept=".pdf,.docx,.txt,.md,.markdown"
                    className="hidden"
                    onChange={handleFileChange}
                    required
                  />
                  <label htmlFor="file-upload" className="cursor-pointer block space-y-2">
                    <FileText className="h-8 w-8 text-cyan-400 mx-auto" />
                    <div className="text-sm font-medium text-slate-200">
                      {uploadFile ? uploadFile.name : "Click or drag file to upload"}
                    </div>
                    <div className="text-xs text-slate-500 font-mono">
                      Supported: .pdf, .docx, .txt, .md (Max 25MB)
                    </div>
                  </label>
                </div>

                <div>
                  <label className="text-xs font-medium text-slate-300 block mb-1">Document Display Name</label>
                  <Input
                    value={documentName}
                    onChange={(e) => setDocumentName(e.target.value)}
                    placeholder="Enter display name"
                    className="bg-slate-950 border-slate-800 text-slate-200"
                  />
                </div>

                <div>
                  <label className="text-xs font-medium text-slate-300 block mb-1">Description (Optional)</label>
                  <Input
                    value={documentDescription}
                    onChange={(e) => setDocumentDescription(e.target.value)}
                    placeholder="Brief description of document content"
                    className="bg-slate-950 border-slate-800 text-slate-200"
                  />
                </div>
              </CardContent>

              <div className="p-4 border-t border-slate-800 flex items-center justify-end gap-3 bg-slate-950/40">
                <Button
                  type="button"
                  variant="ghost"
                  onClick={() => {
                    setIsModalOpen(false);
                    setUploadFile(null);
                    setUploadError(null);
                  }}
                  disabled={isUploading}
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  className="bg-cyan-600 hover:bg-cyan-500 text-white gap-2"
                  disabled={!uploadFile || isUploading}
                >
                  {isUploading ? (
                    <>
                      <RefreshCw className="h-4 w-4 animate-spin" />
                      <span>Ingesting & Indexing...</span>
                    </>
                  ) : (
                    <>
                      <UploadCloud className="h-4 w-4" />
                      <span>Ingest Document</span>
                    </>
                  )}
                </Button>
              </div>
            </form>
          </Card>
        </div>
      )}
    </div>
  );
}

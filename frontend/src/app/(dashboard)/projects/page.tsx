"use client";

import React, { useState } from "react";
import Link from "next/link";
import { FolderKanban, Plus, X, Sparkles, Database, FlaskConical, BookOpen, Layers } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { EmptyState } from "@/components/shared/empty-state";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription, CardFooter } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";

interface DemoProject {
  id: string;
  name: string;
  description: string;
  tags: string[];
  created_at: string;
}

export default function ProjectsPage() {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [projectName, setProjectName] = useState("");
  const [projectDesc, setProjectDesc] = useState("");
  const [projects, setProjects] = useState<DemoProject[]>([]);

  const handleCreateProject = (e: React.FormEvent) => {
    e.preventDefault();
    if (!projectName.trim()) return;

    const newProj: DemoProject = {
      id: Date.now().toString(),
      name: projectName,
      description: projectDesc || "Tabular classification & ML analysis workspace",
      tags: ["tabular", "classification"],
      created_at: new Date().toLocaleDateString(),
    };

    setProjects([newProj, ...projects]);
    setProjectName("");
    setProjectDesc("");
    setIsModalOpen(false);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Projects Hub"
        description="Organize your dataset profiling, ML models, and knowledge bases."
      >
        <Button onClick={() => setIsModalOpen(true)} size="sm" className="gap-2">
          <Plus className="h-4 w-4" />
          <span>Create Project</span>
        </Button>
      </PageHeader>

      {/* Modal Dialog for Create Project (Frontend Demo State) */}
      {isModalOpen && (
        <div className="fixed inset-0 z-50 bg-slate-950/70 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl max-w-md w-full p-6 shadow-2xl space-y-4 animate-in fade-in zoom-in duration-150">
            <div className="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-3">
              <h3 className="text-lg font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
                <FolderKanban className="h-5 w-5 text-indigo-500" />
                <span>Create Workspace Project</span>
              </h3>
              <button
                onClick={() => setIsModalOpen(false)}
                className="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <form onSubmit={handleCreateProject} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold uppercase text-slate-500 dark:text-slate-400 mb-1">
                  Project Title
                </label>
                <Input
                  placeholder="e.g. Customer Churn Analysis"
                  value={projectName}
                  onChange={(e) => setProjectName(e.target.value)}
                  required
                />
              </div>

              <div>
                <label className="block text-xs font-semibold uppercase text-slate-500 dark:text-slate-400 mb-1">
                  Description
                </label>
                <textarea
                  className="flex w-full rounded-md border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 px-3 py-2 text-sm text-slate-900 dark:text-slate-100 shadow-xs placeholder:text-slate-400 dark:placeholder:text-slate-500 focus-visible:outline-hidden focus-visible:ring-2 focus-visible:ring-indigo-500 min-h-20"
                  placeholder="Brief summary of problem scope and objectives..."
                  value={projectDesc}
                  onChange={(e) => setProjectDesc(e.target.value)}
                />
              </div>

              <div className="p-3 bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-900/60 rounded-lg text-xs text-amber-800 dark:text-amber-300 space-y-1 font-mono">
                <p className="font-semibold flex items-center gap-1">
                  <span>ℹ Phase 1 UI Demo State</span>
                </p>
                <p className="text-[11px] leading-tight">
                  This project will be stored in frontend state for testing. MongoDB collection persistence will be connected in Phase 2.
                </p>
              </div>

              <div className="flex justify-end gap-2 pt-2 border-t border-slate-200 dark:border-slate-800">
                <Button type="button" variant="outline" size="sm" onClick={() => setIsModalOpen(false)}>
                  Cancel
                </Button>
                <Button type="submit" size="sm">
                  Create Project
                </Button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Projects List / Empty State */}
      {projects.length === 0 ? (
        <EmptyState
          icon={FolderKanban}
          title="No Projects Created Yet"
          description="Projects group your datasets, machine learning experiment runs, and RAG knowledge bases under a single workspace container."
          action={
            <Button onClick={() => setIsModalOpen(true)} size="sm" className="gap-2">
              <Plus className="h-4 w-4" />
              <span>Create Project Container</span>
            </Button>
          }
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {projects.map((proj) => (
            <Card key={proj.id} className="flex flex-col justify-between hover:border-indigo-500/50 transition-colors">
              <CardHeader className="pb-3">
                <div className="flex items-start justify-between gap-2">
                  <CardTitle className="text-base font-bold truncate">{proj.name}</CardTitle>
                  <Badge variant="outline" className="text-[10px] font-mono shrink-0">
                    Phase 1 Demo
                  </Badge>
                </div>
                <CardDescription className="text-xs line-clamp-2 mt-1">
                  {proj.description}
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="flex flex-wrap gap-1.5">
                  {proj.tags.map((tag) => (
                    <span
                      key={tag}
                      className="px-2 py-0.5 rounded-md bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 text-[10px] font-mono"
                    >
                      #{tag}
                    </span>
                  ))}
                </div>
                <div className="grid grid-cols-3 gap-2 pt-2 border-t border-slate-100 dark:border-slate-800 text-center font-mono text-xs text-slate-500">
                  <div className="p-2 rounded bg-slate-50 dark:bg-slate-900/60">
                    <span className="block font-bold text-slate-800 dark:text-slate-200">0</span>
                    <span className="text-[10px]">Datasets</span>
                  </div>
                  <div className="p-2 rounded bg-slate-50 dark:bg-slate-900/60">
                    <span className="block font-bold text-slate-800 dark:text-slate-200">0</span>
                    <span className="text-[10px]">Exps</span>
                  </div>
                  <div className="p-2 rounded bg-slate-50 dark:bg-slate-900/60">
                    <span className="block font-bold text-slate-800 dark:text-slate-200">0</span>
                    <span className="text-[10px]">KBs</span>
                  </div>
                </div>
              </CardContent>
              <CardFooter className="pt-3 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between text-xs text-slate-400 font-mono">
                <span>Created {proj.created_at}</span>
                <Link href={`/projects/${proj.id}`}>
                  <Button size="sm" variant="ghost" className="h-7 text-xs font-sans">
                    Open Project
                  </Button>
                </Link>
              </CardFooter>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

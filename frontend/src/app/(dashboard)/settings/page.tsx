"use client";

import React, { useState } from "react";
import { Settings, Server, Database, Key, Sun, Moon, Save, Terminal, Shield } from "lucide-react";
import { PageHeader } from "@/components/shared/page-header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { ThemeToggle } from "@/components/ui/theme-toggle";

export default function SettingsPage() {
  const [apiBaseUrl, setApiBaseUrl] = useState("http://localhost:8000/api/v1");
  const [mongoUri, setMongoUri] = useState("mongodb://localhost:27017");
  const [qdrantHost, setQdrantHost] = useState("http://localhost:6333");
  const [savedStatus, setSavedStatus] = useState(false);

  const handleSaveSettings = (e: React.FormEvent) => {
    e.preventDefault();
    setSavedStatus(true);
    setTimeout(() => setSavedStatus(false), 3000);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Workspace Configuration & Settings"
        description="Configure your workspace environment, connection strings, and visual theme."
      />

      <form onSubmit={handleSaveSettings} className="space-y-6 max-w-4xl">
        {/* Appearance & Theme Section */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base font-semibold flex items-center gap-2">
              <Sun className="h-4 w-4 text-amber-500" />
              <span>Appearance & Theme</span>
            </CardTitle>
            <CardDescription>Customize visual workspace theme and layout preferences</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between p-3 rounded-lg bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800">
              <div>
                <p className="text-sm font-medium text-slate-800 dark:text-slate-200">Theme Mode</p>
                <p className="text-xs text-slate-500 dark:text-slate-400">Toggle dark or light theme</p>
              </div>
              <ThemeToggle />
            </div>
          </CardContent>
        </Card>

        {/* Backend & Infrastructure Configuration */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base font-semibold flex items-center gap-2">
              <Server className="h-4 w-4 text-indigo-500" />
              <span>Backend & Infrastructure Endpoints</span>
            </CardTitle>
            <CardDescription>Configure FastAPI REST API base URL and persistence connection strings</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <label className="block text-xs font-semibold uppercase text-slate-500 dark:text-slate-400 mb-1">
                FastAPI REST API Base URL
              </label>
              <Input
                value={apiBaseUrl}
                onChange={(e) => setApiBaseUrl(e.target.value)}
                className="font-mono text-xs"
              />
              <span className="text-[11px] text-slate-400 mt-1 block">
                Target endpoint for backend services (Active in Phase 2)
              </span>
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase text-slate-500 dark:text-slate-400 mb-1">
                MongoDB Connection String
              </label>
              <Input
                value={mongoUri}
                onChange={(e) => setMongoUri(e.target.value)}
                className="font-mono text-xs"
              />
              <span className="text-[11px] text-slate-400 mt-1 block">
                Primary application database URI (Active in Phase 2)
              </span>
            </div>

            <div>
              <label className="block text-xs font-semibold uppercase text-slate-500 dark:text-slate-400 mb-1">
                Qdrant Vector DB Endpoint
              </label>
              <Input
                value={qdrantHost}
                onChange={(e) => setQdrantHost(e.target.value)}
                className="font-mono text-xs"
              />
              <span className="text-[11px] text-slate-400 mt-1 block">
                Vector database host URL (Active in Phase 5 RAG)
              </span>
            </div>
          </CardContent>
        </Card>

        {/* API Credentials Placeholder */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base font-semibold flex items-center gap-2">
              <Key className="h-4 w-4 text-emerald-500" />
              <span>API Credentials & LLM Keys</span>
            </CardTitle>
            <CardDescription>Manage third-party LLM provider keys and model credentials</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <label className="block text-xs font-semibold uppercase text-slate-500 dark:text-slate-400 mb-1">
                Hugging Face Token
              </label>
              <Input
                type="password"
                placeholder="hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxx"
                className="font-mono text-xs"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold uppercase text-slate-500 dark:text-slate-400 mb-1">
                OpenAI API Key (Optional)
              </label>
              <Input
                type="password"
                placeholder="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxx"
                className="font-mono text-xs"
              />
            </div>
          </CardContent>
        </Card>

        {/* Action Button */}
        <div className="flex items-center justify-between pt-2">
          {savedStatus ? (
            <Badge variant="success" className="font-mono">
              ✓ Settings saved locally
            </Badge>
          ) : (
            <span className="text-xs text-slate-500 font-mono">Phase 1 Settings Shell</span>
          )}
          <Button type="submit" size="md" className="gap-2">
            <Save className="h-4 w-4" />
            <span>Save Configuration</span>
          </Button>
        </div>
      </form>
    </div>
  );
}

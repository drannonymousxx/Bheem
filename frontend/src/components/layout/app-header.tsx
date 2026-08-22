"use client";

import React from "react";
import Link from "next/link";
import { Search, Bell, Sparkles, Server, Terminal } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

export function AppHeader() {
  return (
    <header className="h-16 border-b border-slate-200 dark:border-slate-800 bg-white/80 dark:bg-slate-950/80 backdrop-blur-xs sticky top-0 z-10 flex items-center justify-between px-6">
      {/* Search Input & Context */}
      <div className="flex items-center gap-4 flex-1 max-w-md">
        <div className="relative w-full">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
          <Input
            placeholder="Search projects, datasets, experiments..."
            className="pl-9 bg-slate-50 dark:bg-slate-900/60 text-xs border-slate-200 dark:border-slate-800"
          />
        </div>
      </div>

      {/* Header Quick Actions & Status */}
      <div className="flex items-center gap-3">
        <Badge variant="outline" className="hidden sm:flex items-center gap-1.5 font-mono text-xs text-slate-600 dark:text-slate-400 bg-slate-50 dark:bg-slate-900 border-slate-200 dark:border-slate-800">
          <Server className="h-3 w-3 text-amber-500" />
          <span>FastAPI: Standby</span>
        </Badge>

        <Badge variant="outline" className="hidden md:flex items-center gap-1.5 font-mono text-xs text-slate-600 dark:text-slate-400 bg-slate-50 dark:bg-slate-900 border-slate-200 dark:border-slate-800">
          <Terminal className="h-3 w-3 text-emerald-500" />
          <span>MongoDB: Standby</span>
        </Badge>

        <div className="h-4 w-px bg-slate-200 dark:bg-slate-800 mx-1 hidden sm:block" />

        <Link href="/projects">
          <Button size="sm" className="gap-1.5 text-xs">
            <Sparkles className="h-3.5 w-3.5" />
            <span>Workspace</span>
          </Button>
        </Link>
      </div>
    </header>
  );
}

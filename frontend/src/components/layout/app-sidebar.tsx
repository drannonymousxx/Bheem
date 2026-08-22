"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  FolderKanban,
  Database,
  FlaskConical,
  BookOpen,
  MessageSquare,
  CheckCircle2,
  Box,
  Activity,
  Settings,
  ChevronLeft,
  ChevronRight,
  BrainCircuit,
  Sparkles,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { ThemeToggle } from "@/components/ui/theme-toggle";
import { Badge } from "@/components/ui/badge";

export const NAV_ITEMS = [
  {
    name: "Dashboard",
    href: "/dashboard",
    icon: LayoutDashboard,
    badge: null,
  },
  {
    name: "Projects",
    href: "/projects",
    icon: FolderKanban,
    badge: "Core",
  },
  {
    name: "Datasets",
    href: "/datasets",
    icon: Database,
    badge: null,
  },
  {
    name: "Experiments",
    href: "/experiments",
    icon: FlaskConical,
    badge: null,
  },
  {
    name: "Knowledge Base",
    href: "/knowledge-base",
    icon: BookOpen,
    badge: "RAG",
  },
  {
    name: "AI Chat",
    href: "/chat",
    icon: MessageSquare,
    badge: "LLM",
  },
  {
    name: "Evaluations",
    href: "/evaluations",
    icon: CheckCircle2,
    badge: null,
  },
  {
    name: "Models",
    href: "/models",
    icon: Box,
    badge: null,
  },
  {
    name: "Training",
    href: "/training",
    icon: Activity,
    badge: null,
  },
  {
    name: "Settings",
    href: "/settings",
    icon: Settings,
    badge: null,
  },
];

export function AppSidebar() {
  const pathname = usePathname();
  const [collapsed, setCollapsed] = useState(false);

  return (
    <aside
      className={cn(
        "relative flex flex-col border-r border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-950 transition-all duration-300 z-20 shrink-0",
        collapsed ? "w-16" : "w-64"
      )}
    >
      {/* Brand Header */}
      <div className="h-16 flex items-center justify-between px-4 border-b border-slate-200 dark:border-slate-800">
        <Link href="/dashboard" className="flex items-center gap-3 overflow-hidden">
          <div className="h-9 w-9 rounded-xl bg-indigo-600 dark:bg-indigo-600 flex items-center justify-center text-white shrink-0 shadow-sm">
            <BrainCircuit className="h-5 w-5" />
          </div>
          {!collapsed && (
            <div className="flex flex-col">
              <span className="font-bold text-base tracking-tight text-slate-900 dark:text-slate-100 font-mono">
                Bheem Workspace
              </span>
              <span className="text-[10px] text-slate-500 dark:text-slate-400 -mt-0.5">
                AI & Data Science Suite
              </span>
            </div>
          )}
        </Link>
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="h-7 w-7 rounded-md border border-slate-200 dark:border-slate-800 flex items-center justify-center text-slate-500 hover:text-slate-900 dark:hover:text-slate-100 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
          title={collapsed ? "Expand sidebar" : "Collapse sidebar"}
        >
          {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
        </button>
      </div>

      {/* Navigation Menu */}
      <div className="flex-1 overflow-y-auto py-4 px-2 space-y-1">
        {!collapsed && (
          <div className="px-3 pb-2 text-[10px] font-semibold text-slate-400 dark:text-slate-500 uppercase tracking-wider font-mono">
            Navigation
          </div>
        )}
        {NAV_ITEMS.map((item) => {
          const isActive = pathname === item.href || (item.href !== "/dashboard" && pathname.startsWith(item.href));
          const Icon = item.icon;

          return (
            <Link
              key={item.name}
              href={item.href}
              className={cn(
                "group relative flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-all duration-150",
                isActive
                  ? "bg-indigo-50 text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300 font-semibold"
                  : "text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-900/80 hover:text-slate-900 dark:hover:text-slate-200"
              )}
              title={collapsed ? item.name : undefined}
            >
              <Icon
                className={cn(
                  "h-4 w-4 shrink-0 transition-colors",
                  isActive
                    ? "text-indigo-600 dark:text-indigo-400"
                    : "text-slate-400 dark:text-slate-500 group-hover:text-slate-600 dark:group-hover:text-slate-300"
                )}
              />
              {!collapsed && (
                <span className="flex-1 truncate">{item.name}</span>
              )}
              {!collapsed && item.badge && (
                <Badge variant="outline" className="text-[10px] px-1.5 py-0 h-4 font-mono border-slate-300 dark:border-slate-700 text-slate-500">
                  {item.badge}
                </Badge>
              )}
            </Link>
          );
        })}
      </div>

      {/* Footer System Status & Theme */}
      <div className="p-3 border-t border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/50 flex items-center justify-between gap-2">
        {!collapsed ? (
          <div className="flex items-center gap-2 overflow-hidden">
            <div className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse shrink-0" />
            <div className="flex flex-col truncate">
              <span className="text-xs font-medium text-slate-700 dark:text-slate-300 truncate">
                Frontend Active
              </span>
              <span className="text-[10px] text-slate-400 dark:text-slate-500 font-mono truncate">
                Phase 1 Shell
              </span>
            </div>
          </div>
        ) : (
          <div className="h-2 w-2 mx-auto rounded-full bg-emerald-500 animate-pulse" />
        )}
        <ThemeToggle />
      </div>
    </aside>
  );
}

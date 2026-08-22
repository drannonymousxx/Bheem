# Bheem — Product Specification

## Overview

Bheem is a desktop-first web application designed for data scientists, ML engineers, and AI practitioners. It integrates data management, model building, experiment logging, and knowledge-grounded AI interaction into a unified workspace.

## Screen Hierarchy & User Interface Structure

The application features a dark-themed, sidebar-navigated workspace layout designed for high information density and smooth productivity.

### Primary Screens

1. **Landing Page**: Public landing overview detailing workspace capabilities and onboarding actions.
2. **Authentication**: Secure Login & Registration screens (Email/Password, JWT-backed).
3. **Dashboard Shell**: System summary showing recent projects, active training jobs, dataset storage stats, and recent AI chats.
4. **Projects Hub**: Central directory to create, view, organize, and manage workspace projects.
5. **Datasets Screen**: File drop-zone, dataset metadata catalog, and version history.
6. **Dataset Analysis**: Interactive data profiling, column summary statistics, missing value visualization, and correlation heatmaps.
7. **Experiments Hub**: ML experiment tracking dashboard displaying run metrics (Accuracy, F1, RMSE, ROC-AUC), parameter diffs, and training loss curves.
8. **Models Registry**: Catalog of trained model artifacts, evaluation metrics, and deployment/export options.
9. **Training Jobs**: Job queue monitor showing running, queued, and completed ML tasks with log output.
10. **Knowledge Base**: Document management hub (PDF, Markdown, TXT) for RAG corpus management and chunking inspection.
11. **AI Chat & Copilot**: Interactive context-aware chat assistant with source citation rendering, vector search inspection, and model selection.
12. **RAG Evaluation**: Benchmark dashboard measuring faithfulness, answer relevance, context precision, and recall metrics.
13. **Settings**: Workspace configuration, API key management, MongoDB connection status, and theme settings.

## Incremental Scope Policy

Screens are introduced strictly as their corresponding implementation phase arrives.
- **Phase 1 UI Scope**: Sidebar Navigation Shell, Landing Page, Authentication Layout, Dashboard Shell, Projects Hub layout, and reusable UI components.

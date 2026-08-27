const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export interface Project {
  id: string;
  name: string;
  description?: string;
  user_id?: string;
  tags: string[];
  created_at: string;
  updated_at: string;
}

export interface QualityIssue {
  type: string;
  severity: "info" | "warning" | "error";
  message: string;
  location: string;
}

export interface DatasetSummary {
  row_count: number;
  column_count: number;
  duplicate_rows: number;
  duplicate_percentage: number;
  total_missing_cells: number;
  missing_percentage: number;
  quality_score: number;
  quality_rating: "Excellent" | "Good" | "Fair" | "Poor";
  issues: QualityIssue[];
  warnings: string[];
}

export interface NumericStats {
  min?: number;
  max?: number;
  mean?: number;
  median?: number;
  std?: number;
}

export interface CategoricalFrequency {
  value: string;
  count: number;
}

export interface ColumnProfile {
  name: string;
  data_type: string;
  missing_count: number;
  missing_percentage: number;
  unique_count: number;
  unique_percentage: number;
  numeric_stats?: NumericStats;
  top_values?: CategoricalFrequency[];
}

export interface Dataset {
  id: string;
  project_id: string;
  name: string;
  description?: string;
  original_filename: string;
  file_type: "csv" | "parquet" | string;
  file_size: number;
  status: "uploaded" | "processing" | "ready" | "failed" | string;
  error_message?: string;
  row_count: number;
  column_count: number;
  profile_summary?: DatasetSummary;
  created_at: string;
  updated_at: string;
}

export interface DatasetProfileResponse {
  dataset_id: string;
  summary: DatasetSummary;
  columns: ColumnProfile[];
}

export interface PreprocessingConfig {
  test_size: number;
  random_state: number;
  averaging_strategy: string;
}

export interface ConfusionMatrixData {
  labels: string[];
  matrix: number[][];
}

export interface Experiment {
  id: string;
  project_id: string;
  dataset_id: string;
  name: string;
  description?: string;
  problem_type: "classification" | "regression" | string;
  target_column: string;
  feature_columns: string[];
  model_type: string;
  model_parameters: Record<string, any>;
  preprocessing_config: PreprocessingConfig;
  status: "created" | "training" | "completed" | "failed" | string;
  error_message?: string;
  metrics?: Record<string, any>;
  confusion_matrix?: ConfusionMatrixData;
  created_at: string;
  updated_at: string;
}

export interface ExperimentCreatePayload {
  dataset_id: string;
  name: string;
  description?: string;
  problem_type: "classification" | "regression";
  target_column: string;
  feature_columns: string[];
  model_type: string;
  model_parameters?: Record<string, any>;
  preprocessing_config?: Partial<PreprocessingConfig>;
}

async function request<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  const response = await fetch(url, {
    ...options,
    headers: {
      Accept: "application/json",
      ...(options?.headers || {}),
    },
  });

  const json = await response.json();

  if (!response.ok) {
    const errorMsg = json.detail || json.message || `HTTP ${response.status} Error`;
    throw new Error(errorMsg);
  }

  return json.data;
}

export async function fetchProjects(): Promise<Project[]> {
  return request<Project[]>("/projects");
}

export async function createProject(name: string, description?: string): Promise<Project> {
  return request<Project>("/projects", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, description }),
  });
}

export async function fetchProjectDatasets(projectId: string): Promise<Dataset[]> {
  return request<Dataset[]>(`/projects/${projectId}/datasets`);
}

export async function fetchDataset(datasetId: string): Promise<Dataset> {
  return request<Dataset>(`/datasets/${datasetId}`);
}

export async function fetchDatasetProfile(datasetId: string): Promise<DatasetProfileResponse> {
  return request<DatasetProfileResponse>(`/datasets/${datasetId}/profile`);
}

export async function uploadDataset(
  projectId: string,
  file: File,
  name?: string,
  description?: string
): Promise<Dataset> {
  const formData = new FormData();
  formData.append("file", file);
  if (name) formData.append("name", name);
  if (description) formData.append("description", description);

  return request<Dataset>(`/projects/${projectId}/datasets`, {
    method: "POST",
    body: formData,
  });
}

export async function deleteDataset(datasetId: string): Promise<void> {
  await request<{ id: string }>(`/datasets/${datasetId}`, {
    method: "DELETE",
  });
}

export async function fetchProjectExperiments(projectId: string): Promise<Experiment[]> {
  return request<Experiment[]>(`/projects/${projectId}/experiments`);
}

export async function createExperiment(
  projectId: string,
  payload: ExperimentCreatePayload
): Promise<Experiment> {
  return request<Experiment>(`/projects/${projectId}/experiments`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function runExperiment(experimentId: string): Promise<Experiment> {
  return request<Experiment>(`/experiments/${experimentId}/run`, {
    method: "POST",
  });
}

export async function fetchExperiment(experimentId: string): Promise<Experiment> {
  return request<Experiment>(`/experiments/${experimentId}`);
}

export async function deleteExperiment(experimentId: string): Promise<void> {
  await request<{ id: string }>(`/experiments/${experimentId}`, {
    method: "DELETE",
  });
}

// Phase 5 Knowledge Base Interfaces & Methods
export interface KBDocument {
  id: string;
  project_id: string;
  name: string;
  description?: string;
  original_filename: string;
  file_type: "pdf" | "docx" | "txt" | "md" | string;
  mime_type: string;
  file_size: number;
  status: "uploaded" | "processing" | "indexing" | "ready" | "failed" | string;
  error_message?: string;
  page_count: number;
  character_count: number;
  word_count: number;
  chunk_count: number;
  embedding_model?: string;
  embedding_dimension?: number;
  created_at: string;
  updated_at: string;
}

export interface DocumentChunk {
  chunk_id: string;
  document_id: string;
  project_id: string;
  chunk_index: number;
  text: string;
  page_number?: number;
  section?: string;
  character_start: number;
  character_end: number;
  embedding_model?: string;
}

export async function fetchProjectDocuments(projectId: string): Promise<KBDocument[]> {
  return request<KBDocument[]>(`/projects/${projectId}/documents`);
}

export async function uploadDocument(
  projectId: string,
  file: File,
  name?: string,
  description?: string
): Promise<KBDocument> {
  const formData = new FormData();
  formData.append("file", file);
  if (name) formData.append("name", name);
  if (description) formData.append("description", description);

  return request<KBDocument>(`/projects/${projectId}/documents`, {
    method: "POST",
    body: formData,
  });
}

export async function fetchDocument(documentId: string): Promise<KBDocument> {
  return request<KBDocument>(`/documents/${documentId}`);
}

export async function fetchDocumentChunks(documentId: string): Promise<DocumentChunk[]> {
  return request<DocumentChunk[]>(`/documents/${documentId}/chunks`);
}

export async function updateDocument(
  documentId: string,
  payload: { name?: string; description?: string }
): Promise<KBDocument> {
  return request<KBDocument>(`/documents/${documentId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function deleteDocument(documentId: string): Promise<void> {
  await request<{ id: string }>(`/documents/${documentId}`, {
    method: "DELETE",
  });
}

export async function fetchVectorDbHealth(): Promise<{ status: string; service: string }> {
  return request<{ status: string; service: string }>("/health/vector-db");
}

// Phase 6 Hybrid RAG & Chat Interfaces & Methods
export interface RetrievedChunk {
  chunk_id: string;
  document_id: string;
  document_name: string;
  project_id: string;
  chunk_index: number;
  text: string;
  score: number;
  retrieval_method: "dense" | "sparse" | "hybrid" | string;
  page_number?: number;
  section?: string;
  character_start: number;
  character_end: number;
  embedding_model?: string;
}

export interface RetrievalResult {
  query: string;
  project_id: string;
  chunks: RetrievedChunk[];
  dense_count: number;
  sparse_count: number;
  fused_count: number;
}

export interface Citation {
  citation_index: number;
  document_id: string;
  document_name: string;
  chunk_id: string;
  page_number?: number;
  section?: string;
  quoted_text: string;
}

export interface Conversation {
  id: string;
  project_id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ChatMessage {
  id?: string;
  conversation_id: string;
  project_id: string;
  role: "user" | "assistant";
  content: string;
  citations?: Citation[];
  created_at?: string;
}

export interface ChatResponse {
  conversation_id: string;
  user_message: ChatMessage;
  assistant_message: ChatMessage;
  retrieval_summary: {
    dense_count: number;
    sparse_count: number;
    fused_count: number;
    context_count: number;
    is_sufficient: boolean;
  };
}

export interface RAGHealthResponse {
  status: string;
  mongodb: string;
  qdrant: string;
  embedding: string;
  llm_provider: string;
  llm_model: string;
}

export async function searchRag(
  projectId: string,
  query: string,
  documentIds?: string[],
  topK?: number
): Promise<RetrievalResult> {
  return request<RetrievalResult>(`/projects/${projectId}/rag/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, document_ids: documentIds, top_k: topK }),
  });
}

export async function askRag(
  projectId: string,
  query: string,
  conversationId?: string,
  documentIds?: string[]
): Promise<ChatResponse> {
  return request<ChatResponse>(`/projects/${projectId}/rag/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, conversation_id: conversationId, document_ids: documentIds }),
  });
}

export async function fetchRagHealth(projectId: string): Promise<RAGHealthResponse> {
  return request<RAGHealthResponse>(`/projects/${projectId}/rag/health`);
}

export async function createConversation(projectId: string, title?: string): Promise<Conversation> {
  const url = title ? `/projects/${projectId}/conversations?title=${encodeURIComponent(title)}` : `/projects/${projectId}/conversations`;
  return request<Conversation>(url, {
    method: "POST",
  });
}

export async function fetchConversations(projectId: string): Promise<Conversation[]> {
  return request<Conversation[]>(`/projects/${projectId}/conversations`);
}

export async function fetchMessages(conversationId: string, projectId: string): Promise<ChatMessage[]> {
  return request<ChatMessage[]>(`/conversations/${conversationId}/messages?project_id=${projectId}`);
}

// Phase 7 Evaluation & Model Registry Interfaces & Methods
export interface EvaluationMetrics {
  faithfulness: number;
  answer_relevance: number;
  context_precision: number;
  context_recall: number;
  overall_score: number;
}

export interface TestCaseResult {
  query: string;
  ground_truth?: string;
  generated_answer: string;
  retrieved_contexts: string[];
  faithfulness: number;
  answer_relevance: number;
  context_precision: number;
  context_recall: number;
}

export interface EvaluationResponse {
  id: string;
  project_id: string;
  name: string;
  description?: string;
  metrics: EvaluationMetrics;
  test_cases: TestCaseResult[];
  created_at: string;
}

export interface RegisteredModel {
  id: string;
  project_id: string;
  experiment_id: string;
  name: string;
  version: string;
  description?: string;
  problem_type: string;
  model_type: string;
  target_column: string;
  feature_columns: string[];
  metrics: Record<string, any>;
  artifact_path: string;
  file_size: number;
  created_at: string;
}

export interface ModelPredictResponse {
  model_id: string;
  model_name: string;
  version: string;
  problem_type: string;
  predictions: (number | string)[];
  probabilities?: number[][];
}

export async function fetchProjectEvaluations(projectId: string): Promise<EvaluationResponse[]> {
  return request<EvaluationResponse[]>(`/projects/${projectId}/evaluations`);
}

export async function runEvaluation(
  projectId: string,
  payload: {
    name: string;
    description?: string;
    test_cases: {
      query: string;
      ground_truth?: string;
      generated_answer?: string;
      retrieved_contexts?: string[];
    }[];
  }
): Promise<EvaluationResponse> {
  return request<EvaluationResponse>(`/projects/${projectId}/evaluations/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function fetchEvaluation(evalId: string): Promise<EvaluationResponse> {
  return request<EvaluationResponse>(`/evaluations/${evalId}`);
}

export async function fetchProjectModels(projectId: string): Promise<RegisteredModel[]> {
  return request<RegisteredModel[]>(`/projects/${projectId}/models`);
}

export async function registerModel(
  projectId: string,
  payload: { experiment_id: string; name: string; description?: string }
): Promise<RegisteredModel> {
  return request<RegisteredModel>(`/projects/${projectId}/models/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function fetchModel(modelId: string): Promise<RegisteredModel> {
  return request<RegisteredModel>(`/models/${modelId}`);
}

export function getModelDownloadUrl(modelId: string): string {
  return `${API_BASE_URL}/models/${modelId}/download`;
}

export async function predictModel(
  modelId: string,
  inputs: Record<string, any>[]
): Promise<ModelPredictResponse> {
  return request<ModelPredictResponse>(`/models/${modelId}/predict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ inputs }),
  });
}

export async function fetchSystemHealth(): Promise<Record<string, any>> {
  return request<Record<string, any>>("/health");
}




# Bheem — User Flows & Interaction Model

## 1. Authentication Flow
```
User Landing → Login / Signup → Submit Credentials → Backend Validates JWT → Receive Token → Store in HTTP Cookie/Header → Redirect to Dashboard
```

## 2. Project & Dataset Workspace Flow
```
Create Project → Upload Dataset (CSV/Parquet) → File Stored in Local Storage → Record Created in MongoDB datasets Collection → Automatic Data Profiling → View Stats & Feature Distributions
```

## 3. Machine Learning Training & Tracking Flow
```
Select Project & Dataset → Choose Target Column & Problem Type (Classification/Regression) → Select Models (Logistic Regression, Random Forest, XGBoost) → Configure Hyperparameters → Submit Job → Background Execution → Real-time Log Stream → View Metrics (Accuracy/F1/ROC/Loss Curves) → Save Model Artifact to Registry
```

## 4. Knowledge Base & RAG Query Flow (Phase 5-6)
```
Create Knowledge Base → Upload PDF/MD Documents → Document Parsing & Chunking → Store Chunks in MongoDB → Compute Vector Embeddings → Index in Qdrant → Open AI Chat → Enter Query → Hybrid Retrieval (BM25 + Qdrant) → Cross-Encoder Rerank → Context Assembly → LLM Answer + Cited Sources
```

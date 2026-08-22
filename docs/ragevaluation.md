# Bheem — RAG Evaluation Architecture

## Evaluation Framework (Phase 6)

To ensure high quality, non-hallucinatory AI responses, Bheem incorporates a automated evaluation pipeline for RAG pipelines.

## Target Metrics

1. **Faithfulness**: Verifies whether the generated answer is strictly derived from the retrieved context chunks (detecting hallucinations).
2. **Answer Relevance**: Measures how directly the LLM response answers the user query.
3. **Context Precision**: Evaluates whether the retrieved context chunks contain relevant information at high ranks.
4. **Context Recall**: Verifies if all ground-truth facts required to answer the query were retrieved.

## Benchmark Execution

Evaluation benchmark runs process test datasets containing `(question, ground_truth, retrieved_contexts, generated_answer)` tuples, storing result metrics in the MongoDB `evaluations` collection for rendering on the RAG Evaluation dashboard.

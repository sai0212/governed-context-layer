# Governed Context Layer

**Building a reliable, governed context layer for AI data agents using NVIDIA Auto Ontology.**

## 1. Overview

AI agents can query databases and generate SQL, but access to raw schemas alone does not give them a reliable understanding of business concepts.

They need context:

- What does a business metric actually mean?
- How are business entities related?
- Which tables and columns should be used?
- What business rules must be applied?
- When should an agent recognise that a question cannot be answered reliably?

This project explores how a governed context layer, powered by an ontology, can help analytical AI agents understand and interact with business data more consistently.

The initial proof of concept uses **NVIDIA Auto Ontology** and a synthetic retail dataset developed as part of an earlier data engineering project.

## 2. Objective

Build and evaluate a context layer that makes business semantics accessible to analytical AI agents.

The central question:

> Can a shared, governed context layer improve the accuracy, consistency and explainability of AI agents working with business data?

## 3. Initial Scope

The first iteration will focus on a single analytical use case.

| Component | Description |
|---|---|
| Data | Synthetic retail datasets |
| Data source | DuckDB |
| Data format | Parquet |
| Ontology and semantic context | NVIDIA Auto Ontology |
| Agent integration | MCP |
| Agent use case | Analytical question answering |
| Evaluation | Business correctness, SQL accuracy and answerability |

### Initial business entities

- Customers
- Products
- Stores
- Orders
- Order items
- Refunds

### Initial business concepts

- Net revenue
- Discounted sales
- Refund amounts
- Order lifecycle and status
- Customer and product relationships
- Table grain and join relationships

These concepts will be used to evaluate whether the ontology captures the business meaning of the underlying data, rather than simply describing its schema.

## 4. Proposed Architecture

```text
          Synthetic Retail Data
                   |
                   v
             Parquet Files
                   |
                   v
                DuckDB
                   |
                   v
         NVIDIA Auto Ontology
                   |
          Ontology and Semantics
                   |
                   v
          Governed Context Layer
                   |
              MCP / API
                   |
                   v
          Analytical AI Agent
                   |
                   v
          Query Results and
          Business Explanations
                   |
                   v
               Evaluation
```

The architecture will evolve as the proof of concept develops.

## 5. Evaluation Approach

The project will evaluate the analytical agent against a set of business questions with independently established expected results.

Evaluation dimensions:

1. **Metric correctness** — Does the agent apply the correct business definition?
2. **SQL correctness** — Does it use the appropriate tables, joins and aggregations?
3. **Relationship understanding** — Does it respect the grain of the underlying data?
4. **Answerability** — Can it recognise when the available data cannot support a question?
5. **Consistency** — Does shared semantic context produce more consistent answers?

Where feasible, we will compare an agent operating with schema-only context against one using ontology-enriched context.

## 6. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Development and experimentation |
| DuckDB | Analytical database |
| Parquet | Data storage |
| NVIDIA Auto Ontology | Ontology generation and semantic context |
| MCP | Context access for AI agents |
| Git / GitHub | Version control |

Additional technologies may be introduced as the project evolves.

## 7. Future Extensions

The initial proof of concept is deliberately narrow. Potential extensions include:

- External business documentation and SharePoint integration.
- Business glossaries and enterprise knowledge sources.
- Additional analytical and forecasting agents.
- Multi-source context retrieval.
- Context governance, lineage and access control.
- Deployment on Google Cloud Platform.
- Broader evaluation across different agent architectures.

## 8. Project Status

**Current phase: Initial setup and integration**

- [x] Synthetic retail datasets generated.
- [x] Initial business semantics explored.
- [x] DuckDB and Parquet experiments completed.
- [x] Independent project repository established.
- [ ] Persistent DuckDB database created.
- [ ] NVIDIA Auto Ontology deployed locally.
- [ ] Retail data connected and ingested.
- [ ] Ontology generated and reviewed.
- [ ] Analytical agent connected through MCP.
- [ ] Evaluation completed.

## 9. Project Philosophy

The objective is not simply to connect an LLM to a database.

It is to explore how business knowledge can be represented, governed and delivered as reusable context, so that multiple AI agents can reason over data using consistent definitions and relationships.

**A reliable data agent needs more than access to data. It needs access to the meaning of that data.**

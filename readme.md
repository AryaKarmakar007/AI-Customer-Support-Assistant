# AI-Powered Customer Support Automation System using LangGraph

## Overview
This project is an Agentic AI-based Customer Support Automation System built using LangGraph.

The system:
- Classifies customer queries
- Routes queries to specialized agents
- Retrieves company information using RAG
- Stores conversation history using SQLite memory
- Supports Human-in-the-Loop approval
- Generates final responses through a supervisor node

## Features

### Multi-Agent Routing
- Sales Agent
- Account Agent
- Technical Agent
- Billing Agent
- Memory Agent

### RAG Retrieval
Retrieves information from company documents stored in documents.txt.

### Memory
Stores customer interactions in SQLite database (memory.db).

### Human-in-the-Loop
Sensitive requests such as refunds require supervisor approval.

### Supervisor Agent
Provides final approval before response generation.

## Technologies Used
- Python
- LangGraph
- SQLite
- LangChain
- FAISS
- Sentence Transformers

## Project Structure

CustomerSupportProject/
│
├── app.py
├── documents.txt
├── memory.db
└── README.md

## Workflow

User Query
→ Intent Classification
→ Agent Routing
→ RAG Retrieval
→ Approval Check
→ Human Approval (if required)
→ Supervisor Approval
→ Final Response
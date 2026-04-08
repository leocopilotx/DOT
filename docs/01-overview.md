# 01 - Project Overview

## Purpose
This document defines the context, objectives, and technical direction of the backend technical assessment focused on API development and AI integration.

## Scope
The project consists of building a single, modular backend system that integrates three core capabilities:
- A RESTful API for book management
- An AI-powered chatbot for Python-related questions
- A semantic search system using embeddings and vector storage

The goal is not to build three isolated solutions, but a cohesive system where each component follows consistent architectural patterns.

## Project Summary
This project implements a unified FastAPI backend that combines traditional backend development with modern AI capabilities.

Instead of separating concerns into independent services, all features are organized within a shared architecture, emphasizing:
- clear separation of responsibilities
- scalability
- maintainability

## Goals
- Deliver a fully functional and well-structured backend application
- Demonstrate integration between API design and AI services
- Ensure code readability, modularity, and testability
- Provide clear documentation to support evaluation and reproducibility

## Technology Stack
- Python with FastAPI (API layer)
- SQLite with SQLAlchemy (data persistence)
- LangChain + OpenAI API (chatbot logic)
- Embeddings + FAISS (semantic search)
- Pytest (testing)

## Architectural Approach
The system follows a modular layered architecture:
- API layer (routing and request handling)
- Service layer (business logic and AI integration)
- Data layer (database models and persistence)
- Supporting modules (configuration, vector storage, utilities)

This approach ensures each component remains isolated but interoperable.

## Development Strategy
The project is developed in structured phases:

1. Documentation and architecture definition
2. Core API implementation (books + database)
3. AI chatbot integration
4. Semantic search implementation
5. Testing and final adjustments

## Evaluation Awareness
This implementation prioritizes:
- clarity over complexity
- working solutions over unnecessary abstractions
- practical integration of AI features

## Next Steps
- Define detailed requirements (see 02-requirements.md)
- Finalize system architecture (see 03-architecture.md)

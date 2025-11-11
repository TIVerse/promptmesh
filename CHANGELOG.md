# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-11-11

### Added
- Initial release of PromptMesh
- Core graph execution engine with async-first design
- Pydantic models for nodes, edges, and graphs
- Graph validator with cycle detection
- Conditional routing with DSL, predicate, and semantic support
- LLM adapters (OpenAI, Anthropic, Mock)
- Multi-layer caching system (Memory, Redis)
- YAML/JSON graph loaders
- Fluent GraphBuilder API
- High-level Graph API
- Visualization support (Mermaid, Graphviz)
- Execution trace viewer
- Comprehensive test suite (67+ tests)
- Example gallery (basic and advanced)
- CI/CD with GitHub Actions
- Full documentation

### Features
- **Async-first execution**: Non-blocking operations for LLM calls
- **Type-safe**: Full Pydantic validation and type hints
- **Flexible routing**: Support for always, DSL, predicate, and semantic conditions
- **Caching**: Multi-layer cache with TTL and LRU eviction
- **Streaming**: Real-time token streaming for LLM responses
- **Composable**: Build complex workflows from simple components
- **Observable**: Complete execution traces for debugging
- **Extensible**: Custom adapters and cache backends

### Python Support
- Python 3.10+
- Pydantic 2.5+
- Full async/await support

[1.0.0]: https://github.com/abhineeshpriyam/promptmesh/releases/tag/v1.0.0

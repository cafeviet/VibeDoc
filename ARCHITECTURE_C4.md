# VibeDoc Architecture Documentation (C4 Model)

## Table of Contents
1. [Level 1: System Context](#level-1-system-context)
2. [Level 2: Container Diagram](#level-2-container-diagram)
3. [Level 3: Component Diagram](#level-3-component-diagram)
4. [Level 4: Code Diagram](#level-4-code-diagram)
5. [Deployment Architecture](#deployment-architecture)
6. [Data Flow](#data-flow)

---

## Level 1: System Context

The System Context diagram shows how VibeDoc fits into the wider ecosystem and who/what interacts with it.

```mermaid
C4Context
    title System Context Diagram - VibeDoc

    Person(user, "User", "Product Manager, Developer, or Entrepreneur")

    System(vibedoc, "VibeDoc", "AI-powered Product Manager & Architect that generates development plans")

    System_Ext(siliconflow, "SiliconFlow API", "AI model provider (Qwen2.5-72B)")
    System_Ext(mcp_fetch, "Fetch MCP Service", "Web content scraping service")
    System_Ext(mcp_deepwiki, "DeepWiki MCP Service", "DeepWiki.org content extraction")
    System_Ext(browser, "Web Browser", "User's web browser")

    Rel(user, vibedoc, "Enters product ideas, receives development plans", "HTTPS")
    Rel(vibedoc, siliconflow, "Generates AI content", "REST API")
    Rel(vibedoc, mcp_fetch, "Fetches external knowledge", "SSE/HTTP")
    Rel(vibedoc, mcp_deepwiki, "Fetches deepwiki content", "SSE/HTTP")
    Rel(browser, vibedoc, "Accesses UI", "HTTPS")

    UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

### System Description

**VibeDoc** is an AI-powered application that:
- Accepts product ideas from users (text input + optional reference URLs)
- Generates comprehensive development plans in 60-180 seconds
- Provides AI coding prompts for various tools (Claude, ChatGPT, Copilot, Cursor)
- Exports plans in multiple formats (Markdown, HTML, Word, PDF)
- Enables plan editing and customization

### External Dependencies

| System | Purpose | Protocol | Criticality |
|--------|---------|----------|-------------|
| SiliconFlow API | AI text generation | REST/HTTPS | **Critical** |
| Fetch MCP | General web scraping | HTTP 202 + SSE | Optional |
| DeepWiki MCP | DeepWiki.org extraction | HTTP 202 + SSE | Optional |

---

## Level 2: Container Diagram

The Container diagram shows the high-level technical building blocks of VibeDoc.

```mermaid
C4Container
    title Container Diagram - VibeDoc

    Person(user, "User", "Product Manager, Developer")

    Container_Boundary(vibedoc, "VibeDoc System") {
        Container(web_app, "Web Application", "Gradio 5.34.1", "Provides web UI and handles user interactions")
        Container(app_logic, "Application Logic", "Python 3.11+", "Core business logic, AI orchestration")
        ContainerDb(temp_storage, "Temporary Storage", "File System", "Stores temporary markdown files")
    }

    System_Ext(siliconflow, "SiliconFlow API", "AI generation")
    System_Ext(mcp_services, "MCP Services", "External knowledge")

    Rel(user, web_app, "Interacts with", "HTTPS")
    Rel(web_app, app_logic, "Calls", "Python Function Calls")
    Rel(app_logic, temp_storage, "Reads/Writes", "File I/O")
    Rel(app_logic, siliconflow, "Generates content", "REST API")
    Rel(app_logic, mcp_services, "Fetches knowledge", "HTTP/SSE")

    UpdateLayoutConfig($c4ShapeInRow="2", $c4BoundaryInRow="1")
```

### Container Details

#### 1. Web Application (Gradio)
- **Technology**: Gradio 5.34.1
- **Purpose**: Provides web-based user interface
- **Responsibilities**:
  - Render UI components (textboxes, buttons, markdown)
  - Handle user input events
  - Display generated content
  - Manage file downloads
- **Port**: 7860 (default)
- **Deployment**: Single-process web server

#### 2. Application Logic (Python)
- **Technology**: Python 3.11+
- **Purpose**: Core business logic and orchestration
- **Modules**:
  - `app.py` / `app_new.py` - Main orchestration
  - `ai_generator.py` - AI generation logic
  - `content_processor.py` - Content validation
  - `mcp_service.py` - External knowledge
  - `validation_utils.py` - Input validation
  - `ui_handlers.py` - UI callbacks
- **Key Features**:
  - AI prompt construction
  - API integration
  - Content quality scoring
  - Multi-format export

#### 3. Temporary Storage
- **Technology**: File System
- **Purpose**: Store temporary markdown files
- **Location**: OS temp directory
- **Lifecycle**: Created on demand, cleaned up automatically
- **Size**: Small (KB per file)

---

## Level 3: Component Diagram

The Component diagram shows the internal structure of the Application Logic container.

```mermaid
C4Component
    title Component Diagram - VibeDoc Application Logic

    Container_Boundary(app_logic, "Application Logic") {
        Component(main_app, "Main Application", "app.py", "Gradio interface orchestration")

        Component(validation, "Validation Utils", "validation_utils.py", "Input validation")
        Component(mcp_service, "MCP Service", "mcp_service.py", "External knowledge retrieval")
        Component(content_proc, "Content Processor", "content_processor.py", "Content validation and fixing")
        Component(ai_gen, "AI Generator", "ai_generator.py", "AI plan generation")
        Component(ui_handlers, "UI Handlers", "ui_handlers.py", "UI callback functions")

        Component(config, "Configuration", "config.py", "App configuration")
        Component(export_mgr, "Export Manager", "export_manager.py", "Multi-format export")
        Component(prompt_opt, "Prompt Optimizer", "prompt_optimizer.py", "Input optimization")
        Component(explain_mgr, "Explanation Manager", "explanation_manager.py", "Process transparency")
        Component(plan_edit, "Plan Editor", "plan_editor.py", "Plan editing")
        Component(mcp_client, "Enhanced MCP Client", "enhanced_mcp_client.py", "Async MCP calls")
    }

    System_Ext(siliconflow, "SiliconFlow API")
    System_Ext(mcp_ext, "MCP Services")

    Rel(main_app, validation, "Validates input")
    Rel(main_app, ai_gen, "Generates plan")
    Rel(main_app, ui_handlers, "Handles callbacks")
    Rel(ai_gen, mcp_service, "Fetches knowledge")
    Rel(ai_gen, content_proc, "Validates content")
    Rel(ai_gen, siliconflow, "Calls API")
    Rel(mcp_service, mcp_client, "Uses")
    Rel(mcp_client, mcp_ext, "Calls")
    Rel(main_app, export_mgr, "Exports plans")
    Rel(main_app, prompt_opt, "Optimizes input")
    Rel(ai_gen, explain_mgr, "Tracks process")
    Rel(ui_handlers, plan_edit, "Edits plan")
    Rel(main_app, config, "Uses")

    UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

### Component Responsibilities

#### Core Components

| Component | Responsibilities | Lines | Key Functions |
|-----------|-----------------|-------|---------------|
| **Main Application** | Gradio UI orchestration, event wiring | 350 | `create_gradio_interface()`, event handlers |
| **AI Generator** | AI plan generation, API calls | 762 | `generate_development_plan()` |
| **Content Processor** | Content validation, quality scoring | 349 | `validate_and_fix_content()`, `calculate_quality_score()` |
| **MCP Service** | External knowledge retrieval | 275 | `fetch_external_knowledge()`, `fetch_knowledge_from_url_via_mcp()` |
| **UI Handlers** | UI callback functions | 679 | `enable_plan_editing()`, `format_response()` |
| **Validation Utils** | Input validation | 45 | `validate_input()`, `validate_url()` |

#### Supporting Components

| Component | Purpose | Dependencies |
|-----------|---------|--------------|
| **Configuration** | Centralized config management | `python-dotenv` |
| **Export Manager** | Multi-format document export | `python-docx`, `reportlab` |
| **Prompt Optimizer** | AI-powered input enhancement | SiliconFlow API |
| **Explanation Manager** | Process transparency & SOP | None |
| **Plan Editor** | Section-level plan editing | None |
| **Enhanced MCP Client** | Async MCP service integration | `requests` |

---

## Level 4: Code Diagram

The Code diagram shows the internal structure of key components.

### AI Generator Component Detail

```mermaid
classDiagram
    class AIGenerator {
        +generate_development_plan(user_idea, reference_url)
        -_build_system_prompt()
        -_build_user_prompt()
        -_call_ai_api()
        -_process_response()
        -_validate_content()
    }

    class ContentProcessor {
        +validate_and_fix_content(content)
        +calculate_quality_score(content)
        +fix_mermaid_syntax(content)
        +enhance_mermaid_blocks(content)
        +validate_and_clean_links(content)
        +fix_date_consistency(content)
    }

    class MCPService {
        +fetch_external_knowledge(reference_url)
        +fetch_knowledge_from_url_via_mcp(url)
        +get_mcp_status_display()
        -_validate_url_accessibility()
    }

    class EnhancedMCPClient {
        +call_fetch_mcp_async(url)
        +call_deepwiki_mcp_async(url)
        -_get_sse_endpoint()
        -_listen_sse_events()
    }

    AIGenerator --> ContentProcessor : validates content
    AIGenerator --> MCPService : fetches knowledge
    MCPService --> EnhancedMCPClient : uses for async calls

    class ExplanationManager {
        +start_processing()
        +add_processing_step()
        +get_processing_explanation()
        -processing_steps: List
    }

    AIGenerator --> ExplanationManager : tracks process
```

### Key Class Structures

#### Configuration Classes

```python
@dataclass
class MCPServiceConfig:
    name: str
    url: Optional[str]
    api_key: Optional[str]
    timeout: int
    enabled: bool

@dataclass
class AIModelConfig:
    provider: str
    model_name: str
    api_key: str
    api_url: str
    max_tokens: int
    temperature: float
    timeout: int

class AppConfig:
    environment: str
    debug: bool
    port: int
    ai_model: AIModelConfig
    mcp_services: Dict[str, MCPServiceConfig]
    features: Dict[str, bool]
```

#### Processing Classes

```python
@dataclass
class EditableSection:
    section_id: str
    title: str
    content: str
    section_type: str
    level: int
    start_line: int
    end_line: int
    is_editable: bool

@dataclass
class ProcessingStep:
    stage: ProcessingStage
    title: str
    description: str
    timestamp: str
    duration: float
    success: bool
    details: Dict[str, Any]
    quality_score: Optional[float]

@dataclass
class AsyncMCPResult:
    success: bool
    data: str
    service_name: str
    execution_time: float
    session_id: Optional[str]
    error_message: Optional[str]
```

---

## Deployment Architecture

### Single-Server Deployment (Current)

```mermaid
graph TB
    subgraph "Production Server"
        subgraph "Docker Container (Optional)"
            APP[Python App<br/>app.py]
            GRADIO[Gradio Server<br/>:7860]
        end

        FS[File System<br/>Temp Storage]
    end

    subgraph "External Services"
        SILICON[SiliconFlow API<br/>api.siliconflow.cn]
        MCP_F[Fetch MCP<br/>ModelScope]
        MCP_D[DeepWiki MCP<br/>ModelScope]
    end

    USERS[Users] -->|HTTPS| GRADIO
    GRADIO --> APP
    APP --> FS
    APP -->|REST API| SILICON
    APP -->|HTTP/SSE| MCP_F
    APP -->|HTTP/SSE| MCP_D

    style APP fill:#4A90E2
    style GRADIO fill:#50C878
    style SILICON fill:#FF6B6B
    style MCP_F fill:#FFD93D
    style MCP_D fill:#FFD93D
```

### ModelScope Platform Deployment

```mermaid
graph TB
    subgraph "ModelScope Platform"
        subgraph "VibeDoc Space"
            SPACE[Gradio Space<br/>Auto-scaled]
            APP[Application Code]
            ENV[Environment Variables]
        end

        CDN[CDN<br/>Static Assets]
    end

    subgraph "External Services"
        SILICON[SiliconFlow API]
        MCP[MCP Services]
    end

    USERS[Users] -->|HTTPS| CDN
    CDN --> SPACE
    SPACE --> APP
    APP -->|API Key from ENV| SILICON
    APP -->|HTTP/SSE| MCP

    style SPACE fill:#4A90E2
    style APP fill:#50C878
    style CDN fill:#95E1D3
```

### Deployment Configurations

| Environment | Platform | URL | Auto-scaling | Port |
|-------------|----------|-----|--------------|------|
| Development | Local | localhost:7860 | No | 7860 |
| Production | ModelScope | modelscope.cn/studios/... | Yes | Auto |
| Docker | Self-hosted | 0.0.0.0:7860 | No | 7860 |

---

## Data Flow

### Main Generation Flow

```mermaid
sequenceDiagram
    actor User
    participant UI as Gradio UI
    participant App as Main App
    participant Valid as Validation
    participant MCP as MCP Service
    participant AI as AI Generator
    participant Content as Content Processor
    participant Export as Export Manager

    User->>UI: Enter product idea + optional URL
    User->>UI: Click "Generate"

    UI->>App: generate_development_plan()
    App->>Valid: validate_input()
    Valid-->>App: validation result

    alt has reference URL
        App->>MCP: fetch_external_knowledge()
        MCP->>MCP: validate URL
        MCP->>MCP: call MCP services
        MCP-->>App: external knowledge
    end

    App->>AI: build AI prompts
    AI->>AI: construct system prompt
    AI->>AI: construct user prompt
    AI->>AI: call SiliconFlow API

    Note over AI: Wait 60-180s for generation

    AI-->>App: raw AI response

    App->>Content: validate_and_fix_content()
    Content->>Content: fix_mermaid_syntax()
    Content->>Content: validate_and_clean_links()
    Content->>Content: fix_date_consistency()
    Content->>Content: calculate_quality_score()
    Content-->>App: validated content

    App-->>UI: display plan
    UI-->>User: show generated plan

    User->>UI: Click "Export"
    UI->>Export: export(content, format)
    Export-->>UI: file download
    UI-->>User: download file
```

### MCP Service Integration Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant MCP as MCP Service
    participant Client as Enhanced MCP Client
    participant Fetch as Fetch MCP
    participant Deep as DeepWiki MCP

    App->>MCP: fetch_external_knowledge(url)
    MCP->>MCP: validate URL accessibility

    alt URL is deepwiki.org
        MCP->>Client: call_deepwiki_mcp_async()
        Client->>Deep: POST /sse (HTTP 202)
        Deep-->>Client: session_id
        Client->>Deep: SSE listen
        Deep-->>Client: stream results
        Client-->>MCP: AsyncMCPResult
    else Other URLs
        MCP->>Client: call_fetch_mcp_async()
        Client->>Fetch: POST /sse (HTTP 202)
        Fetch-->>Client: session_id
        Client->>Fetch: SSE listen
        Fetch-->>Client: stream results
        Client-->>MCP: AsyncMCPResult
    end

    MCP-->>App: formatted knowledge
```

---

## Technology Stack

### Core Technologies

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| **Frontend** | Gradio | 5.34.1 | Web UI framework |
| **Backend** | Python | 3.11+ | Application logic |
| **AI Model** | Qwen2.5-72B-Instruct | Latest | Text generation |
| **API Provider** | SiliconFlow | - | AI model hosting |

### Key Dependencies

```python
# Core Framework
gradio==5.34.1              # Web interface
requests>=2.31.0            # HTTP client

# Configuration
python-dotenv>=0.19.0       # Environment variables
pydantic>=1.10.0            # Data validation

# Async Support
aiofiles>=22.0              # Async file operations
anyio>=3.0                  # Async primitives

# Content Processing
markdown>=3.8.2             # Markdown processing

# Export Formats
python-docx>=1.2.0          # Word export
reportlab>=4.4.3            # PDF export
html2text>=2024.4.24        # HTML processing
```

---

## Performance Characteristics

### Response Times

| Operation | Typical Time | Max Time | Notes |
|-----------|-------------|----------|-------|
| Input Validation | < 10ms | 50ms | Synchronous |
| Idea Optimization | 5-20s | 30s | AI call |
| MCP Knowledge Fetch | 5-30s | 60s | External service |
| Plan Generation | 60-180s | 300s | AI generation |
| Content Validation | 1-5s | 10s | Synchronous |
| Export (MD/HTML) | < 1s | 2s | Fast |
| Export (DOCX/PDF) | 2-5s | 10s | Document generation |

### Resource Usage

| Resource | Development | Production | Notes |
|----------|------------|-----------|-------|
| **Memory** | 500 MB | 1-2 GB | Gradio + Python |
| **CPU** | Low | Medium | Mostly I/O bound |
| **Disk** | 100 MB | 500 MB | Code + temp files |
| **Network** | High | High | API calls |

---

## Security Architecture

### Security Layers

```mermaid
graph TB
    subgraph "Input Layer"
        INPUT[User Input]
        VALID[Validation]
    end

    subgraph "Processing Layer"
        API[API Key Management]
        ENV[Environment Variables]
        SANITIZE[Content Sanitization]
    end

    subgraph "Output Layer"
        EXPORT[Export Security]
        TEMP[Temp File Cleanup]
    end

    INPUT --> VALID
    VALID --> SANITIZE
    SANITIZE --> API
    API --> ENV
    ENV --> EXPORT
    EXPORT --> TEMP

    style VALID fill:#50C878
    style API fill:#FFD93D
    style SANITIZE fill:#4A90E2
```

### Security Measures

| Layer | Measure | Implementation |
|-------|---------|---------------|
| **Input** | Validation | Length checks, format validation |
| **Input** | URL validation | `urlparse()`, accessibility check |
| **API** | Key management | Environment variables only |
| **API** | Timeout limits | 300s max per request |
| **Content** | Link sanitization | Remove invalid/fake URLs |
| **Content** | XSS prevention | HTML escaping |
| **Export** | Temp file cleanup | Auto-cleanup on exit |
| **Network** | HTTPS only | All external APIs |

---

## Scalability Considerations

### Current Limitations

| Aspect | Current | Bottleneck | Solution |
|--------|---------|-----------|----------|
| **Concurrency** | Single process | Gradio queue | Add load balancer |
| **API Calls** | Sequential | AI API timeout | Add caching |
| **Storage** | Temp files | File system | Add database |
| **Sessions** | Stateless | No user data | Add session store |

### Scaling Strategies

#### Horizontal Scaling
```
Load Balancer
├── VibeDoc Instance 1
├── VibeDoc Instance 2
└── VibeDoc Instance 3
```

#### Vertical Scaling
- Increase memory for better caching
- More CPU for parallel processing
- Faster network for API calls

#### Caching Strategy
```python
# Redis cache for:
- Generated plans (24h TTL)
- MCP service results (1h TTL)
- AI optimization results (1h TTL)
```

---

## Monitoring & Observability

### Metrics to Track

| Category | Metrics | Tools |
|----------|---------|-------|
| **Performance** | Response times, generation success rate | Logging |
| **Errors** | API failures, MCP timeouts, validation errors | Exception tracking |
| **Usage** | Requests per hour, exports per format | Analytics |
| **Quality** | Content quality scores, user satisfaction | Scoring system |

### Logging Structure

```python
# Log Levels
DEBUG: Detailed trace information
INFO: General informational messages
WARNING: Warning messages (non-critical)
ERROR: Error messages (need attention)

# Log Format
timestamp - module - level - message
```

---

## Future Architecture Improvements

### Short Term (1-3 months)
- [ ] Add Redis caching for API responses
- [ ] Implement request queuing system
- [ ] Add health check endpoints
- [ ] Implement rate limiting

### Medium Term (3-6 months)
- [ ] Microservices architecture
  - Separate AI generation service
  - Separate MCP service wrapper
  - Separate export service
- [ ] Add database for user sessions
- [ ] Implement WebSocket for real-time updates
- [ ] Add metrics dashboard

### Long Term (6-12 months)
- [ ] Kubernetes deployment
- [ ] Multi-region support
- [ ] CDN integration
- [ ] Advanced caching strategy
- [ ] Real-time collaboration features

---

## References

- **C4 Model**: https://c4model.com/
- **Gradio Documentation**: https://gradio.app/docs/
- **SiliconFlow API**: https://siliconflow.cn/
- **MCP Services**: ModelScope Platform

---

**Document Version**: 1.0
**Last Updated**: 2025-01-21
**Author**: Claude Code (claude.ai/code)
**Status**: ✅ Complete


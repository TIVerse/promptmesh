# promptmesh — SDK Architecture Diagrams
## Visual Architecture & Flow Diagrams

**Version:** 1.0.0  
**Date:** November 11, 2025  
**Author:** Abhineesh Priyam  

---

## Table of Contents

1. [SDK Architecture](#1-sdk-architecture)
2. [Data Flow Diagrams](#2-data-flow-diagrams)
3. [Component Diagrams](#3-component-diagrams)
4. [Execution Flows](#4-execution-flows)
5. [Example Graphs](#5-example-graphs)

---

## 1. SDK Architecture

### 1.1 High-Level SDK Architecture

```mermaid
graph TB
    subgraph "Client Application"
        App[Python Application]
        Config[Configuration]
    end

    subgraph "promptmesh SDK"
        SDK[SDK Interface]
        Loaders[Graph Loaders<br/>YAML/JSON/Python]
    end

    subgraph "Core Engine"
        Executor[GraphExecutor]
        Router[Router]
        Validator[Validator]
        Cache[Cache Manager]
    end

    subgraph "Node Runners"
        LLMRunner[LLM Runner]
        EmbedRunner[Embedding Runner]
        RetrievalRunner[Retrieval Runner]
        TransformRunner[Transform Runner]
    end

    subgraph "Adapters"
        OpenAI[OpenAI Adapter]
        Anthropic[Anthropic Adapter]
        Local[Local Model Adapter]
        Custom[Custom Adapters]
    end

    subgraph "Storage (Optional)"
        Memory[(In-Memory Cache)]
        Redis[(Redis Cache)]
    end

    App --> SDK
    Config --> SDK
    SDK --> Loaders
    Loaders --> Executor

    Executor --> Router
    Executor --> Validator
    Executor --> Cache

    Executor --> LLMRunner
    Executor --> EmbedRunner
    Executor --> RetrievalRunner
    Executor --> TransformRunner

    LLMRunner --> OpenAI
    LLMRunner --> Anthropic
    LLMRunner --> Local
    LLMRunner --> Custom

    Cache --> Memory
    Cache --> Redis

    style SDK fill:#e1f5ff
    style Executor fill:#ffe1e1
    style Cache fill:#fff4e1
```

### 1.2 Layered Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        A1[User Application]
        A2[Configuration]
        A3[Graph Definitions]
    end

    subgraph "SDK Interface Layer"
        B1[Graph Builder API]
        B2[YAML Loader]
        B3[JSON Loader]
    end

    subgraph "Core Layer"
        C1[Graph Executor]
        C2[Router]
        C3[Validator]
        C4[Context Manager]
    end

    subgraph "Execution Layer"
        D1[Node Runners]
        D2[Cache Manager]
        D3[Visualization]
    end

    subgraph "Adapter Layer"
        E1[LLM Adapters]
        E2[Embedding Adapters]
        E3[Vector Store Adapters]
    end

    A1 --> B1
    A2 --> B1
    A3 --> B2
    A3 --> B3

    B1 --> C1
    B2 --> C1
    B3 --> C1

    C1 --> D1
    C1 --> D2
    C1 --> D3

    D1 --> E1
    D1 --> E2
    D1 --> E3

    style B1 fill:#e1f5ff
    style C1 fill:#ffe1e1
    style D2 fill:#fff4e1
```

---

## 2. Data Flow Diagrams

### 2.1 Local Execution Flow

```mermaid
sequenceDiagram
    participant App as Python App
    participant SDK as promptmesh SDK
    participant Executor as GraphExecutor
    participant Cache as Cache Manager
    participant Runner as Node Runner
    participant Adapter as LLM Adapter

    App->>SDK: graph.run(inputs)
    SDK->>Executor: Execute Graph
    
    Executor->>Executor: Load Graph Definition
    Executor->>Executor: Initialize Context
    Executor->>Executor: Identify Entry Nodes
    
    loop For Each Node
        Executor->>Cache: Check Cache
        alt Cache Hit
            Cache-->>Executor: Cached Result
        else Cache Miss
            Executor->>Runner: Execute Node
            Runner->>Adapter: Call LLM/Service
            Adapter-->>Runner: Response
            Runner-->>Executor: Node Result
            Executor->>Cache: Store Result
        end
        
        Executor->>Executor: Update Context
        Executor->>Executor: Evaluate Edges
        Executor->>Executor: Route to Next Nodes
    end
    
    Executor-->>SDK: Execution Result
    SDK-->>App: Return Results
```

### 2.2 Streaming Execution Flow

```mermaid
sequenceDiagram
    participant App as Python App
    participant SDK as promptmesh SDK
    participant Executor as GraphExecutor
    participant Runner as Node Runner
    participant Adapter as LLM Adapter

    App->>SDK: graph.run_stream(inputs)
    SDK->>Executor: Execute Graph (Streaming)
    
    Executor->>Runner: Execute Node (Async)
    Runner->>Adapter: Stream Request
    
    loop Token Stream
        Adapter-->>Runner: Token
        Runner-->>Executor: Token
        Executor-->>SDK: Token
        SDK-->>App: yield Token
    end
    
    Runner-->>Executor: Node Complete
    Executor->>Executor: Route to Next Node
    
    Executor-->>SDK: Complete
    SDK-->>App: StopIteration
```

### 2.3 Conditional Routing Flow

```mermaid
flowchart TD
    Start([Run Graph]) --> LoadGraph[Load Graph Definition]
    LoadGraph --> InitContext[Initialize Context]
    InitContext --> ExecuteNode[Execute Current Node]
    
    ExecuteNode --> CheckCache{Cache Hit?}
    CheckCache -->|Yes| CachedResult[Use Cached Result]
    CheckCache -->|No| RunNode[Run Node via Adapter]
    
    RunNode --> StoreCache[Store in Cache]
    StoreCache --> UpdateState[Update Context]
    CachedResult --> UpdateState
    
    UpdateState --> EvaluateEdges[Evaluate Outgoing Edges]
    
    EvaluateEdges --> HasEdges{Has Edges?}
    HasEdges -->|No| IsExit{Exit Node?}
    
    HasEdges -->|Yes| CheckCondition{Evaluate Conditions}
    
    CheckCondition -->|DSL| EvalDSL[Parse & Evaluate Expression]
    CheckCondition -->|Semantic| EvalSemantic[Compute Similarity]
    CheckCondition -->|Predicate| EvalPredicate[Execute Function]
    CheckCondition -->|Always| SelectEdge[Select Edge]
    
    EvalDSL --> SelectEdge
    EvalSemantic --> SelectEdge
    EvalPredicate --> SelectEdge
    
    SelectEdge --> MultipleEdges{Multiple Edges?}
    MultipleEdges -->|Yes| ApplyPriority[Apply Priority Rules]
    MultipleEdges -->|No| QueueNext[Queue Next Node]
    
    ApplyPriority --> QueueNext
    
    QueueNext --> CheckLoop{Loop Detected?}
    CheckLoop -->|Yes| CheckLimit{Under Loop Limit?}
    CheckLimit -->|Yes| ExecuteNode
    CheckLimit -->|No| LoopError[Loop Limit Error]
    
    CheckLoop -->|No| ExecuteNode
    
    IsExit -->|Yes| CollectOutputs[Collect Outputs]
    IsExit -->|No| ExecuteNode
    
    CollectOutputs --> ReturnResults[Return Results to App]
    ReturnResults --> End([End])
    
    LoopError --> End

    style Start fill:#90EE90
    style End fill:#FFB6C1
    style CheckCache fill:#FFE4B5
    style ExecuteNode fill:#87CEEB
```

### 2.4 Cache Flow

```mermaid
flowchart LR
    subgraph "Request Flow"
        Request[Node Execution] --> CheckL1{L1 Cache<br/>In-Memory}
        CheckL1 -->|Hit| ReturnL1[Return from L1]
        CheckL1 -->|Miss| CheckL2{L2 Cache<br/>Redis}
        CheckL2 -->|Hit| StoreL1[Store in L1]
        StoreL1 --> ReturnL2[Return from L2]
        CheckL2 -->|Miss| Execute[Execute via Adapter]
        Execute --> StoreL2[Store in L2]
        StoreL2 --> StoreL1_2[Store in L1]
        StoreL1_2 --> ReturnNew[Return Result]
    end

    subgraph "Cache Management"
        TTL[TTL Expiration]
        Eviction[LRU Eviction]
        Invalidation[Version Invalidation]
    end

    TTL -.-> CheckL1
    TTL -.-> CheckL2
    Eviction -.-> CheckL1
    Invalidation -.-> CheckL1
    Invalidation -.-> CheckL2

    style CheckL1 fill:#FFE4B5
    style CheckL2 fill:#FFE4B5
    style Execute fill:#87CEEB
```

---

## 3. Component Diagrams

### 3.1 Core Components

```mermaid
graph TB
    subgraph "Graph Execution Engine"
        Executor[GraphExecutor]
        Router[Router]
        Validator[Validator]
        Context[Context Manager]
        
        Executor --> Router
        Executor --> Validator
        Executor --> Context
    end

    subgraph "Node Runners"
        LLMRunner[LLM Runner]
        EmbeddingRunner[Embedding Runner]
        RetrievalRunner[Retrieval Runner]
        TransformRunner[Transform Runner]
        
        Executor --> LLMRunner
        Executor --> EmbeddingRunner
        Executor --> RetrievalRunner
        Executor --> TransformRunner
    end

    subgraph "Support Services"
        Cache[Cache Manager]
        Visualization[Visualization]
        Loaders[Graph Loaders]
        
        Executor --> Cache
        Executor --> Visualization
        Loaders --> Executor
    end

    subgraph "Adapters"
        LLMAdapter[LLM Adapters]
        VectorAdapter[Vector Store Adapters]
        
        LLMRunner --> LLMAdapter
        RetrievalRunner --> VectorAdapter
    end

    style Executor fill:#ffe1e1
    style Cache fill:#fff4e1
```

### 3.2 Adapter Architecture

```mermaid
graph LR
    subgraph "Base Layer"
        BaseAdapter[BaseAdapter<br/>Abstract Class]
    end

    subgraph "LLM Adapters"
        OpenAI[OpenAIAdapter]
        Anthropic[AnthropicAdapter]
        Local[LocalModelAdapter]
        Mock[MockAdapter]
    end

    subgraph "Embedding Adapters"
        OpenAIEmbed[OpenAIEmbedding]
        SentenceT[SentenceTransformers]
        MockEmbed[MockEmbedding]
    end

    subgraph "Vector Store Adapters"
        Qdrant[QdrantAdapter]
        FAISS[FAISSAdapter]
        MockVector[MockVectorStore]
    end

    BaseAdapter --> OpenAI
    BaseAdapter --> Anthropic
    BaseAdapter --> Local
    BaseAdapter --> Mock
    BaseAdapter --> OpenAIEmbed
    BaseAdapter --> SentenceT
    BaseAdapter --> MockEmbed
    BaseAdapter --> Qdrant
    BaseAdapter --> FAISS
    BaseAdapter --> MockVector

    style BaseAdapter fill:#e1f5ff
```

---

## 4. Execution Flows

### 4.1 Graph Loading & Validation

```mermaid
sequenceDiagram
    participant App as Application
    participant Loader as YAML Loader
    participant Validator as Graph Validator
    participant Graph as Graph Object

    App->>Loader: Load "workflow.yaml"
    Loader->>Loader: Parse YAML
    Loader->>Graph: Create Graph Object
    
    Graph->>Validator: Validate Graph
    Validator->>Validator: Check DAG Structure
    Validator->>Validator: Validate Node IDs
    Validator->>Validator: Validate Edge References
    Validator->>Validator: Check Entry/Exit Nodes
    
    alt Validation Passed
        Validator-->>Graph: Valid
        Graph-->>Loader: Graph Instance
        Loader-->>App: Ready to Execute
    else Validation Failed
        Validator-->>Graph: Validation Errors
        Graph-->>Loader: Raise Exception
        Loader-->>App: ValidationError
    end
```

### 4.2 Multi-Node Execution

```mermaid
sequenceDiagram
    participant Executor as GraphExecutor
    participant Cache as Cache Manager
    participant Runner as LLM Runner
    participant Adapter as OpenAI Adapter
    participant Router as Router

    Executor->>Executor: Identify Entry Nodes
    
    loop For Each Node
        Executor->>Cache: Check Cache(node_id, inputs)
        
        alt Cache Hit
            Cache-->>Executor: Cached Result
        else Cache Miss
            Executor->>Runner: Execute Node
            Runner->>Adapter: API Request
            Adapter-->>Runner: LLM Response
            Runner-->>Executor: Node Output
            Executor->>Cache: Store Result
        end
        
        Executor->>Executor: Update Context
        
        Executor->>Router: Get Next Nodes
        Router->>Router: Evaluate Conditions
        Router-->>Executor: Next Node IDs
        
        alt Has Next Nodes
            Executor->>Executor: Queue Next Nodes
        else No Next Nodes
            Executor->>Executor: Check if Exit Node
        end
    end
    
    Executor->>Executor: Collect Final Outputs
```

---

## 5. Example Graphs

### 5.1 Simple Chat Bot

```mermaid
graph TD
    Start([User Message]) --> Greeter[LLM Node: Greeter<br/>Generate Response]
    Greeter --> End([Response])

    style Start fill:#90EE90
    style End fill:#FFB6C1
    style Greeter fill:#87CEEB
```

### 5.2 Customer Support Flow

```mermaid
graph TD
    Start([User Query]) --> Classifier[LLM: Classify Intent]
    
    Classifier --> CheckConf{Confidence > 0.8?}
    
    CheckConf -->|Yes| Retrieve[Retrieval: Search KB]
    CheckConf -->|No| Clarify[LLM: Ask Clarifying Q]
    
    Clarify --> Classifier
    
    Retrieve --> HasResults{Found Results?}
    
    HasResults -->|Yes| Synthesize[LLM: Generate Answer]
    HasResults -->|No| Escalate[Transform: Create Ticket]
    
    Synthesize --> Sentiment[LLM: Check Sentiment]
    
    Sentiment --> IsNegative{Negative?}
    
    IsNegative -->|Yes| Escalate
    IsNegative -->|No| Send[Send Response]
    
    Escalate --> Notify[Transform: Notify Agent]
    Notify --> End([End])
    
    Send --> End

    style Start fill:#90EE90
    style End fill:#FFB6C1
    style Classifier fill:#87CEEB
    style Synthesize fill:#87CEEB
```

### 5.3 Content Generation Pipeline

```mermaid
graph TB
    Start([Topic]) --> Research[LLM: Research Topics]
    
    Research --> Outline[LLM: Generate Outline]
    
    Outline --> Section1[LLM: Write Section 1]
    Outline --> Section2[LLM: Write Section 2]
    Outline --> Section3[LLM: Write Section 3]
    
    Section1 --> FactCheck1[LLM: Fact Check S1]
    Section2 --> FactCheck2[LLM: Fact Check S2]
    Section3 --> FactCheck3[LLM: Fact Check S3]
    
    FactCheck1 --> Assemble[Transform: Assemble Post]
    FactCheck2 --> Assemble
    FactCheck3 --> Assemble
    
    Assemble --> SEO[LLM: SEO Optimization]
    
    SEO --> Metadata[LLM: Generate Metadata]
    
    Metadata --> End([Complete Post])

    style Start fill:#90EE90
    style End fill:#FFB6C1
    style Research fill:#87CEEB
    style Section1 fill:#87CEEB
    style Section2 fill:#87CEEB
    style Section3 fill:#87CEEB
```

### 5.4 RAG (Retrieval-Augmented Generation)

```mermaid
graph LR
    Start([User Query]) --> Embed[Embedding: Query Embedding]
    
    Embed --> Retrieve[Retrieval: Vector Search]
    
    Retrieve --> Rerank[Transform: Rerank Results]
    
    Rerank --> Context[Transform: Format Context]
    
    Context --> Generate[LLM: Generate Answer<br/>with Context]
    
    Generate --> Citations[Transform: Add Citations]
    
    Citations --> End([Response with Citations])

    style Start fill:#90EE90
    style End fill:#FFB6C1
    style Embed fill:#DDA0DD
    style Retrieve fill:#FFE4B5
    style Generate fill:#87CEEB
```

### 5.5 Multi-Agent Research System

```mermaid
graph TB
    Start([Research Query]) --> Planner[LLM: Research Planner]
    
    Planner --> SubQ[Transform: Generate Sub-Questions]
    
    SubQ --> Agent1[LLM: Web Search Agent]
    SubQ --> Agent2[LLM: Academic Search Agent]
    SubQ --> Agent3[LLM: Code Search Agent]
    
    Agent1 --> Filter1[Transform: Filter & Rank]
    Agent2 --> Filter2[Transform: Filter & Rank]
    Agent3 --> Filter3[Transform: Filter & Rank]
    
    Filter1 --> Synthesize[LLM: Synthesize Findings]
    Filter2 --> Synthesize
    Filter3 --> Synthesize
    
    Synthesize --> Verify[LLM: Verify Consistency]
    
    Verify --> Complete{Coverage<br/>Complete?}
    
    Complete -->|No| IdentifyGaps[LLM: Identify Gaps]
    IdentifyGaps --> SubQ
    
    Complete -->|Yes| Final[LLM: Final Report]
    
    Final --> End([Research Report])

    style Start fill:#90EE90
    style End fill:#FFB6C1
    style Planner fill:#87CEEB
    style Synthesize fill:#87CEEB
```

### 5.6 Conditional Routing Example

```mermaid
graph TD
    Start([Input Text]) --> Classifier[LLM: Classify Type]
    
    Classifier -->|type=='question'| QA[LLM: Answer Question]
    Classifier -->|type=='command'| Execute[Transform: Execute Command]
    Classifier -->|type=='creative'| Generate[LLM: Creative Generation]
    Classifier -->|else| Default[LLM: Default Response]
    
    QA --> End([Output])
    Execute --> End
    Generate --> End
    Default --> End

    style Start fill:#90EE90
    style End fill:#FFB6C1
    style Classifier fill:#87CEEB
    style QA fill:#87CEEB
    style Generate fill:#87CEEB
    style Default fill:#87CEEB
```

### 5.7 Iterative Refinement

```mermaid
graph TD
    Start([Initial Prompt]) --> Generate[LLM: Generate Draft]
    
    Generate --> Evaluate[LLM: Evaluate Quality]
    
    Evaluate --> CheckQuality{Quality Score<br/>> 0.8?}
    
    CheckQuality -->|No| CheckIter{Iterations<br/>< 3?}
    CheckQuality -->|Yes| Finalize[Transform: Finalize]
    
    CheckIter -->|Yes| Refine[LLM: Refine with Feedback]
    CheckIter -->|No| BestEffort[Transform: Use Best Attempt]
    
    Refine --> Generate
    
    BestEffort --> End([Output])
    Finalize --> End

    style Start fill:#90EE90
    style End fill:#FFB6C1
    style Generate fill:#87CEEB
    style Evaluate fill:#87CEEB
    style Refine fill:#87CEEB
```

---

**End of Diagrams Document**

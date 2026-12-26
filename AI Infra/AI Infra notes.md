
LLM Inference system

```mermaid
flowchart TD
    A["User Request"] --> B["API Server"]
    B --> C["Tokenizer"]
    C --> D["Request Queue"]
    D --> E["Scheduler"]

    E --> F["Prefill"]
    F --> G["KV Cache"]
    F --> H["First Token"]
    H --> I["Decode"]
    G --> I
    I --> J["Next Token"]
    J --> K{"Finished?"}
    K -->|No| I
    K -->|Yes| L["End of Response"]

    style F fill:#cfe5fa,stroke:#456,color:#123
    style G fill:#f9d5d5,stroke:#456,color:#123
    style I fill:#cfe5fa,stroke:#456,color:#123
    style E fill:#ffebba,stroke:#456,color:#123
    style D fill:#ffebba,stroke:#456,color:#123
    style H fill:#d8efd8,stroke:#456,color:#123
```









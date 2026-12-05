---
license: mit
language:
- en
pretty_name: RAG From Scratch - Sample Policy Documents
task_categories:
- question-answering
size_categories:
- n<1K
configs:
- config_name: default
  data_files:
  - split: train
    path: "*.txt"
---

# RAG From Scratch: sample documents

Two short, fictional company policy documents used as the knowledge base for the
[RAG From Scratch](https://huggingface.co/spaces/EmranAIShaper/rag-from-scratch) Space:

- `it_policy.txt`: password resets, VPN access, incident management, software installation
- `hr_leave_policy.md`: annual, sick and parental leave, remote work

Add `.txt`, `.md` or `.pdf` files here and restart the Space to re-index them.

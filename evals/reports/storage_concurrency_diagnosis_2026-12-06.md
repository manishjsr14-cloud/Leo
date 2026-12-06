# Storage concurrency diagnosis: with and without the reader thread

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.19
Commit: 9684592

Same parts, writers and reader as tests/test_storage_concurrency.py (200 rounds, barrier), called in one process; 'no_reader' leaves the reader job out. Counts from a fresh connection.

- no_reader run 1: 0 errors, still running []; kinds {}; rows {'checkpoints': 200, 'writes': 200, 'audit': 200, 'memories': 200, 'vectors': 200, 'tasks': 200, 'notes': 200}
- no_reader run 2: 0 errors, still running []; kinds {}; rows {'checkpoints': 200, 'writes': 200, 'audit': 200, 'memories': 200, 'vectors': 200, 'tasks': 200, 'notes': 200}
- no_reader run 3: 0 errors, still running []; kinds {}; rows {'checkpoints': 200, 'writes': 200, 'audit': 200, 'memories': 200, 'vectors': 200, 'tasks': 200, 'notes': 200}
- with_reader run 1: 157 errors, still running []; kinds {'memory: OperationalError: database is locked': 7, 'tasks: OperationalError: database is locked': 150}; rows {'checkpoints': 200, 'writes': 200, 'audit': 200, 'memories': 193, 'vectors': 193, 'tasks': 50, 'notes': 50}
- with_reader run 2: 4 errors, still running []; kinds {'memory: OperationalError: database is locked': 4}; rows {'checkpoints': 200, 'writes': 200, 'audit': 200, 'memories': 196, 'vectors': 196, 'tasks': 200, 'notes': 200}
- with_reader run 3: 9 errors, still running []; kinds {'memory: OperationalError: database is locked': 9}; rows {'checkpoints': 200, 'writes': 200, 'audit': 200, 'memories': 191, 'vectors': 191, 'tasks': 200, 'notes': 200}

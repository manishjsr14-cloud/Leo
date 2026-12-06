# Storage concurrency test, after (10 runs)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.19
Commit: 9684592
Test: tests/test_storage_concurrency.py (--runxfail)

Result: 0 of 10 runs passed.

- Run 1: FAIL (1 failed in 13.20s)
  - `AssertionError: 6 errors, first: [('memory', 38, 'OperationalError: database is locked'), ('memory', 47, 'OperationalError: database is locked'), ('memory', 112, 'OperationalError: database is locked'), ('memory', 121, 'OperationalError: database is locked'), ('memory', 130, 'OperationalError: database is locked')]`
  - `assert [('memory', 3...e is locked')] == []`
  - ``
- Run 2: FAIL (1 failed in 14.66s)
  - `AssertionError: 5 errors, first: [('memory', 42, 'OperationalError: database is locked'), ('memory', 53, "TypeError: int() argument must be a string, a bytes-like object or a real number, not 'NoneType'"), ('memory', 59, 'DatabaseError: no more rows available'), ('memory', 82, 'OperationalError: database is locked'), ('memory', 146, 'OperationalError: database is locked')]`
  - `assert [('memory', 4...e is locked')] == []`
  - ``
- Run 3: FAIL (1 failed in 13.20s)
  - `AssertionError: 2 errors, first: [('memory', 175, 'OperationalError: database is locked'), ('memory', 184, 'OperationalError: database is locked')]`
  - `assert [('memory', 1...e is locked')] == []`
  - ``
- Run 4: FAIL (1 failed in 11.54s)
  - `AssertionError: 107 errors, first: [('memory', 60, 'OperationalError: database is locked'), ('tasks', 97, 'OperationalError: database is locked'), ('tasks', 98, 'OperationalError: database is locked'), ('tasks', 99, 'OperationalError: database is locked'), ('tasks', 100, 'OperationalError: database is locked')]`
  - `assert [('memory', 6...locked'), ...] == []`
  - ``
- Run 5: FAIL (1 failed in 11.77s)
  - `AssertionError: 110 errors, first: [('memory', 41, 'OperationalError: database is locked'), ('tasks', 92, 'OperationalError: database is locked'), ('tasks', 93, 'OperationalError: database is locked'), ('tasks', 94, 'OperationalError: database is locked'), ('tasks', 95, 'OperationalError: database is locked')]`
  - `assert [('memory', 4...locked'), ...] == []`
  - ``
- Run 6: FAIL (1 failed in 17.05s)
  - `AssertionError: 4 errors, first: [('memory', 55, 'OperationalError: database is locked'), ('memory', 122, 'OperationalError: database is locked'), ('memory', 124, 'OperationalError: database is locked'), ('memory', 133, 'OperationalError: database is locked')]`
  - `assert [('memory', 5...e is locked')] == []`
  - ``
- Run 7: FAIL (1 failed in 24.01s)
  - `AssertionError: 3 errors, first: [('memory', 3, "TypeError: int() argument must be a string, a bytes-like object or a real number, not 'NoneType'"), ('memory', 33, 'OperationalError: database is locked'), ('memory', 138, "TypeError: int() argument must be a string, a bytes-like object or a real number, not 'NoneType'")]`
  - `assert [('memory', 3... 'NoneType'")] == []`
  - ``
- Run 8: FAIL (1 failed in 29.17s)
  - `AssertionError: 4 errors, first: [('memory', 2, 'OperationalError: database is locked'), ('memory', 61, 'OperationalError: database is locked'), ('memory', 68, 'OperationalError: database is locked'), ('memory', 102, 'OperationalError: database is locked')]`
  - `assert [('memory', 2...e is locked')] == []`
  - ``
- Run 9: FAIL (1 failed in 21.13s)
  - `AssertionError: 4 errors, first: [('memory', 84, 'OperationalError: database is locked'), ('memory', 115, 'OperationalError: database is locked'), ('memory', 122, 'OperationalError: database is locked'), ('memory', 191, 'DatabaseError: another row available')]`
  - `assert [('memory', 8...w available')] == []`
  - ``
- Run 10: FAIL (1 failed in 14.61s)
  - `AssertionError: 39 errors, first: [('memory', 2, 'OperationalError: database is locked'), ('memory', 42, 'OperationalError: database is locked'), ('memory', 50, 'OperationalError: database is locked'), ('memory', 69, 'OperationalError: database is locked'), ('memory', 155, 'OperationalError: database is locked')]`
  - `assert [('memory', 2...locked'), ...] == []`
  - ``

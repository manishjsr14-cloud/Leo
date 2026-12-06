# Storage concurrency test, before (10 runs)

Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB); power: plugged in (battery 100 %); Ollama: 0.40.19
Commit: e799153
Test: tests/test_storage_concurrency.py (--runxfail)

Result: 0 of 10 runs passed.

- Run 1: FAIL (1 failed in 6.38s)
  - `AssertionError: 66 errors, first: [('memory', 5, 'SystemError: error return without exception set'), ('tasks', 9, 'DatabaseError: cannot start a transaction within a transaction'), ('audit', 13, 'DatabaseError: cannot start a transaction within a transaction'), ('audit', 23, 'OperationalError: cannot commit - no transaction is active'), ('memory', 25, 'DatabaseError: UNIQUE constraint failed on vec_memories primary key')]`
  - `assert [('memory', 5...active'), ...] == []`
  - ``
- Run 2: FAIL (1 failed in 4.76s)
  - `AssertionError: 57 errors, first: [('checkpointer', 0, 'OperationalError: cannot start a transaction within a transaction'), ('checkpointer', 1, "SystemError: <method 'commit' of 'sqlite3.Connection' objects> returned NULL without setting an exception"), ('tasks', 7, 'OperationalError: cannot commit - no transaction is active'), ('tasks', 9, 'DatabaseError: not an error'), ('checkpointer', 9, 'OperationalError: cannot commit - no transaction is active')]`
  - `assert [('checkpoint... error'), ...] == []`
  - ``
- Run 3: FAIL (1 failed in 4.73s)
  - `AssertionError: 60 errors, first: [('memory', 3, 'SystemError: error return without exception set'), ('memory', 10, 'OperationalError: cannot commit - no transaction is active'), ('memory', 13, 'OperationalError: not an error'), ('tasks', 20, 'SystemError: error return without exception set'), ('tasks', 22, 'OperationalError: cannot commit - no transaction is active')]`
  - `assert [('memory', 3...active'), ...] == []`
  - ``
- Run 4: FAIL (1 failed in 4.90s)
  - `AssertionError: 44 errors, first: [('tasks', 2, 'DatabaseError: no more rows available'), ('tasks', 5, 'SystemError: error return without exception set'), ('tasks', 6, 'OperationalError: not an error'), ('tasks', 8, 'DatabaseError: not an error'), ('audit', 8, 'SystemError: error return without exception set')]`
  - `assert [('tasks', 2,... error'), ...] == []`
  - ``
- Run 5: FAIL (1 failed in 5.59s)
  - `AssertionError: 59 errors, first: [('checkpointer', 0, 'OperationalError: cannot commit - no transaction is active'), ('tasks', 1, 'DatabaseError: another row available'), ('tasks', 4, 'DatabaseError: another row available'), ('memory', 7, 'SystemError: error return without exception set'), ('memory', 9, 'OperationalError: not an error')]`
  - `assert [('checkpoint...on set'), ...] == []`
  - ``
- Run 6: FAIL (1 failed in 4.67s)
  - `AssertionError: 86 errors, first: [('memory', 0, "TypeError: int() argument must be a string, a bytes-like object or a real number, not 'NoneType'"), ('memory', 2, 'OperationalError: cannot start a transaction within a transaction'), ('checkpointer', 10, 'OperationalError: not an error'), ('memory', 11, 'DatabaseError: not an error'), ('tasks', 16, 'OperationalError: cannot commit - no transaction is active')]`
  - `assert [('memory', 0...ry key'), ...] == []`
  - ``
- Run 7: FAIL (1 failed in 4.59s)
  - `AssertionError: 73 errors, first: [('tasks', 0, 'OperationalError: cannot commit - no transaction is active'), ('tasks', 6, 'SystemError: error return without exception set'), ('memory', 8, 'SystemError: error return without exception set'), ('tasks', 11, 'OperationalError: not an error'), ('tasks', 17, 'OperationalError: not an error')]`
  - `assert [('tasks', 0,... error'), ...] == []`
  - ``
- Run 8: FAIL (1 failed in 6.12s)
  - `AssertionError: 61 errors, first: [('memory', 0, 'SystemError: <built-in method __exit__ of sqlite3.Connection object at 0x000001F72C487F10> returned NULL without setting an exception'), ('tasks', 0, "SystemError: <method 'commit' of 'sqlite3.Connection' objects> returned NULL without setting an exception"), ('tasks', 1, 'OperationalError: cannot commit - no transaction is active'), ('audit', 3, 'DatabaseError: cannot commit - no transaction is active'), ('tasks', 8, 'OperationalError: cannot commit - no transaction is active')]`
  - `assert [('memory', 0...active'), ...] == []`
  - ``
- Run 9: FAIL (1 failed in 4.75s)
  - `AssertionError: 60 errors, first: [('memory', 0, 'OperationalError: cannot commit - no transaction is active'), ('memory', 1, "TypeError: int() argument must be a string, a bytes-like object or a real number, not 'NoneType'"), ('audit', 1, 'OperationalError: cannot commit - no transaction is active'), ('tasks', 1, 'OperationalError: cannot commit - no transaction is active'), ('memory', 8, 'DatabaseError: UNIQUE constraint failed on vec_memories primary key')]`
  - `assert [('memory', 0... error'), ...] == []`
  - ``
- Run 10: FAIL (1 failed in 4.61s)
  - `AssertionError: 72 errors, first: [('tasks', 0, 'DatabaseError: cannot commit - no transaction is active'), ('memory', 5, 'OperationalError: cannot commit - no transaction is active'), ('memory', 6, 'OperationalError: not an error'), ('memory', 8, 'OperationalError: UNIQUE constraint failed on vec_memories primary key'), ('memory', 10, 'OperationalError: UNIQUE constraint failed on vec_memories primary key')]`
  - `assert [('tasks', 0,...active'), ...] == []`
  - ``

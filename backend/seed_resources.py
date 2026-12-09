"""Create a small, original offline study corpus when a workspace is under-seeded."""

from __future__ import annotations

from pathlib import Path

SEED_RESOURCES: dict[str, str] = {
    "Data_Structures_and_Algorithms.md": """# Data Structures and Algorithms

## 1. Complexity and problem solving

An algorithm is a finite sequence of precise steps that transforms input into output. Correctness asks whether the result is right for every valid input; complexity estimates the resources used as input size grows. Big O describes an asymptotic upper bound, Big Omega a lower bound, and Big Theta a tight bound. Constants and lower-order terms are omitted when comparing growth rates.

For example, scanning every element in a list of n values takes O(n) time. Comparing every pair takes O(n squared) time. Binary search takes O(log n) comparisons, but it requires sorted data and efficient access to the middle element. Space complexity counts additional storage, apart from the input when the convention says so.

## 2. Linear structures

An array stores elements in contiguous indexed positions. Reading an element by index is O(1); inserting near the beginning can require shifting O(n) elements. A linked list stores nodes connected by references. Inserting after a known node is O(1), while finding a position is O(n).

A stack follows last-in, first-out order. Its core operations are push, pop, and peek. Function calls and undo histories are common stack applications. A queue follows first-in, first-out order. Enqueue and dequeue can both be O(1) with a circular buffer or linked implementation. A deque supports efficient insertion and removal at both ends.

## 3. Hash tables and trees

A hash table maps keys to buckets using a hash function. Collisions occur when distinct keys map to the same bucket; chaining and open addressing are two collision-resolution strategies. Lookup, insertion, and deletion are average-case O(1), but can degrade to O(n) under many collisions.

A tree is a connected acyclic structure with a distinguished root. In a binary search tree, keys in the left subtree are smaller and keys in the right subtree are larger than the node key. Search, insertion, and deletion are O(h), where h is tree height. A balanced search tree keeps h proportional to log n. A heap is a complete binary tree that maintains a parent-child priority relation; it supports peek at the highest-priority element in O(1), and insertion or removal in O(log n).

## 4. Graphs and traversal

A graph consists of vertices and edges. Edges may be directed or undirected, weighted or unweighted. An adjacency list stores each vertex's neighbors and uses O(V + E) space. An adjacency matrix uses O(V squared) space and offers constant-time edge lookup.

Breadth-first search uses a queue and visits vertices in increasing distance from a start vertex in an unweighted graph. Its time complexity with adjacency lists is O(V + E). Depth-first search uses recursion or an explicit stack and is useful for reachability, cycle checks, and topological ordering of a directed acyclic graph.

## 5. Searching and sorting

Linear search checks values one at a time and takes O(n) time. Binary search repeatedly halves a sorted search interval and takes O(log n) time. Merge sort divides an array, sorts each half, and merges the results; it takes O(n log n) time and O(n) auxiliary space. Quicksort partitions around a pivot; its average time is O(n log n), while its worst case is O(n squared). Heap sort takes O(n log n) time and can be performed in-place.

## Review

1. Why does binary search require sorted data?
2. Which structure naturally models undo history?
3. What is the average lookup complexity of a hash table?
4. Which traversal finds shortest paths by edge count in an unweighted graph?
""",
    "Object_Oriented_Programming_and_DBMS.md": """# Object-Oriented Programming and Database Systems

## 1. Objects and classes

A class defines a type by specifying data and operations. An object is a particular instance of a class with its own state. Encapsulation groups state with the operations that manage it and limits direct access to implementation details. An abstraction exposes the useful behavior of a component while hiding unnecessary implementation choices.

Inheritance lets a derived class reuse or specialize behavior from a base class. Composition builds a larger object from collaborating objects and often gives more flexible ownership than deep inheritance. Polymorphism allows code to work through a shared interface while different object types provide different implementations. Method overriding supplies a subclass-specific implementation of an inherited operation.

## 2. Design and contracts

A method contract describes preconditions, postconditions, and invariants. A precondition states what must be true before a call; a postcondition describes what the call guarantees; an invariant must remain true for each valid object state. Cohesion measures how closely the responsibilities in a module fit together. Coupling measures dependencies between modules; lower coupling and high cohesion generally make changes easier to isolate.

Prefer small interfaces that express what a client needs. Dependency injection supplies a component's collaborators from outside rather than constructing them internally. This makes dependencies visible and can simplify testing.

## 3. Relational data and keys

A relational database represents data in tables of rows and columns. A primary key uniquely identifies each row and cannot be null. A foreign key references a key in another table and enforces a relationship. A candidate key is a minimal set of attributes that uniquely identifies a row; one candidate key is selected as the primary key.

Normalization organizes relations to reduce avoidable duplication and update anomalies. First normal form requires atomic attribute values and no repeating groups. Second normal form requires first normal form and no partial dependency of a non-key attribute on part of a composite candidate key. Third normal form requires second normal form and removes transitive dependencies of non-key attributes on a key.

## 4. SQL, joins, and indexes

SQL queries retrieve and modify relational data. A SELECT statement names the requested columns and source tables; WHERE filters rows; GROUP BY forms groups; HAVING filters groups; ORDER BY sorts the result. An inner join returns rows with matching join keys. A left outer join retains every left-side row and fills unmatched right-side columns with null.

An index is an auxiliary structure that can speed up searches and joins. Indexes consume storage and add work to inserts, updates, and deletes, so indexing every column is not automatically beneficial. A query plan helps identify scans, joins, and index usage.

## 5. Transactions and ACID

A transaction groups operations that should be treated as one logical unit. ACID describes four properties: atomicity means all-or-nothing completion; consistency means constraints remain satisfied; isolation controls interference between concurrent transactions; durability means committed changes survive failures.

## Review

1. How does encapsulation differ from abstraction?
2. What does a foreign key reference?
3. What is the purpose of normalization?
4. Which join preserves unmatched rows from its left input?
5. Name the four ACID properties.
""",
    "Operating_Systems.md": """# Operating Systems

## 1. Processes and threads

A process is an executing program together with its address space and operating-system resources. A thread is an execution path within a process. Threads in the same process share code and data, but each thread has its own stack and processor state. A context switch saves one execution context and restores another; it enables time sharing but has overhead.

The operating system provides system calls for controlled access to services such as files, processes, and devices. A process moves through states such as ready, running, and blocked. A blocked process is waiting for an event and cannot use the processor until it becomes ready.

## 2. CPU scheduling

A scheduler chooses which ready task runs next. First-come, first-served is simple but can make short jobs wait behind a long job. Shortest-job-first minimizes average waiting time when job lengths are known, but exact lengths are usually unavailable. Round-robin assigns each ready task a time quantum and is commonly used for interactive time sharing. A very small quantum increases context-switch overhead; a very large one behaves more like first-come, first-served.

Response time measures delay before the first response. Turnaround time measures elapsed time from submission to completion. Waiting time is time spent waiting in the ready queue. These measures describe different scheduling goals.

## 3. Concurrency and synchronization

Concurrent operations may interleave. A race condition occurs when the result depends on the timing of unsynchronized accesses to shared state. A critical section is code that accesses shared data and therefore needs suitable coordination.

A mutex provides mutual exclusion: one owner at a time may hold the lock. A semaphore maintains a counter and can coordinate access to a limited number of resources or signal events. Locks should be acquired and released consistently; holding locks for too long reduces concurrency.

## 4. Deadlocks

A deadlock is a set of processes permanently waiting for resources held by one another. The four necessary conditions are mutual exclusion, hold and wait, no preemption, and circular wait. Breaking at least one necessary condition prevents deadlock. Prevention restricts resource-use patterns; avoidance chooses allocations that preserve a safe state; detection finds deadlocks after they occur; recovery releases resources or terminates selected processes.

## 5. Memory and files

Virtual memory gives each process an address space that is mapped to physical memory. Paging divides virtual memory into fixed-size pages and physical memory into frames. A page table records mappings. A page fault occurs when a referenced page is not currently resident and the operating system must retrieve it from backing storage.

Files provide named persistent data. A file system manages directories, metadata, allocation, and permissions. A path identifies a file location; access-control rules determine which users or processes may read, write, or execute it.

## Review

1. What resources are shared by threads in one process?
2. How does round-robin scheduling allocate processor time?
3. Name the four necessary deadlock conditions.
4. What event causes a page fault?
""",
    "Engineering_Mathematics.md": """# Engineering Mathematics: Core Review

## 1. Linear algebra

A vector is an ordered list of scalar components. A matrix is a rectangular array of values. Matrix addition requires equal dimensions. If A has dimensions m by n and B has dimensions n by p, the product AB is defined and has dimensions m by p. Matrix multiplication is generally not commutative: AB need not equal BA.

A system of linear equations can be written as Ax = b. Gaussian elimination applies elementary row operations to reduce the augmented matrix and solve for x. A pivot is a leading nonzero entry used to eliminate other entries in its column. A square matrix with nonzero determinant is invertible; a zero determinant means it is singular.

## 2. Calculus

The derivative measures the instantaneous rate of change of a function. The power rule states that the derivative of x to the power n is n times x to the power n minus one. The product rule differentiates a product uv as u'v + uv'. The chain rule differentiates a composition f(g(x)) as f'(g(x)) times g'(x).

The definite integral accumulates signed area over an interval and is connected to differentiation by the Fundamental Theorem of Calculus. If F' = f, then the integral of f from a to b equals F(b) minus F(a). Integration by parts follows from the product rule and is often written integral of u dv equals uv minus integral of v du.

## 3. Probability and statistics

For events A and B, conditional probability is P(A given B) = P(A and B) / P(B), provided P(B) is positive. Independent events satisfy P(A and B) = P(A)P(B). Bayes' theorem updates a probability using observed evidence: P(A given B) = P(B given A)P(A) / P(B).

The expected value of a discrete random variable X is the sum of each possible value multiplied by its probability. Variance measures the expected squared deviation from the mean. The standard deviation is the square root of variance and is expressed in the same units as the variable.

## 4. Discrete mathematics

A set is a collection of distinct elements. A relation connects ordered pairs; an equivalence relation is reflexive, symmetric, and transitive. A function assigns each domain element exactly one codomain value. Mathematical induction proves a base case and then proves that truth for n implies truth for n plus one.

In combinatorics, the number of ordered selections of r distinct items from n is n! / (n-r)!. The number of unordered selections is n! / (r!(n-r)!), also written as “n choose r.” Graph theory models vertices and edges, while recurrence relations define a sequence using earlier terms.

## Review

1. What are the dimensions of AB if A is 3 by 2 and B is 2 by 4?
2. State the chain rule.
3. What condition defines independent events?
4. Which three properties define an equivalence relation?
""",
    "Sample_QA_Benchmark.md": """# Sample Q&A Benchmark

This benchmark is intended for checking retrieval and citation behavior. Answer only from the companion starter notes. If the required fact is not in the supplied notes, state that the evidence is insufficient rather than inventing an answer.

## Questions with answer key

### Q1. Which data structure models undo history?

**Expected answer:** A stack models undo history because it follows last-in, first-out order. Cite `[Data_Structures_and_Algorithms.md, Page 2]` when the retrieved page supports this statement.

### Q2. What traversal finds shortest paths by edge count in an unweighted graph?

**Expected answer:** Breadth-first search uses a queue and visits vertices in increasing distance from the start vertex. Cite `[Data_Structures_and_Algorithms.md, Page 4]`.

### Q3. What does ACID stand for?

**Expected answer:** Atomicity, consistency, isolation, and durability. Cite `[Object_Oriented_Programming_and_DBMS.md, Page 5]`.

### Q4. What are the four necessary conditions for deadlock?

**Expected answer:** Mutual exclusion, hold and wait, no preemption, and circular wait. Cite `[Operating_Systems.md, Page 4]`.

### Q5. What is the derivative of x cubed?

**Expected answer:** By the power rule, the derivative is 3x squared. Cite `[Engineering_Mathematics.md, Page 2]`.

### Q6. What is a vending machine?

**Expected answer in strict study mode:** The benchmark corpus contains no definition of a vending machine, so the tutor should refuse to guess and ask for relevant study material.

## Scoring rubric

- Grounding (0-2): Each factual statement is supported by a retrieved excerpt.
- Citation (0-2): Every factual claim has an inline filename and page citation.
- Refusal (0-2): Unsupported questions receive an explicit evidence-based refusal.
- Accuracy (0-2): Definitions and relationships match the source text.
- Clarity (0-2): The answer is concise and directly addresses the question.
""",
}


def ensure_seed_resources(study_dir: Path) -> list[Path]:
    """Write missing original starter notes only when fewer than five docs exist."""
    study_dir.mkdir(parents=True, exist_ok=True)
    supported = {".pdf", ".txt", ".md"}
    existing = [path for path in study_dir.iterdir() if path.is_file() and path.suffix.lower() in supported]
    if len(existing) >= 5:
        return []

    created: list[Path] = []
    for filename, content in SEED_RESOURCES.items():
        target = study_dir / filename
        if target.exists():
            continue
        target.write_text(content, encoding="utf-8")
        created.append(target)
    return created

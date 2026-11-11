# QUANTUM ESTATE X — PHASE 07.5 CRITICAL PATH METHOD
## Mathematical Formulation, DAG Validation, Float Analysis & Algorithmic Implementation

**Document ID:** `QEX-METH-07.5-CPM`  
**Phase:** Phase 07.5 — Project Scheduling & Engineering Risk Intelligence  

---

## 1. Graph Theoretical Formulation

A project schedule is represented as an edge-weighted Directed Acyclic Graph (DAG):
$$G = (V, E, D)$$
where:
- $V = \{v_1, v_2, \dots, v_n\}$ is the finite set of Work Breakdown Structure activities.
- $E \subseteq V \times V$ is the set of directed precedence dependencies $(u, v)$ where activity $u$ must finish before activity $v$ can commence.
- $D: V \to \mathbb{Z}^+$ assigns a strictly positive working-day duration to each activity.

---

## 2. Cycle Detection via Kahn's Topological Sort

Before computing CPM passes, the engine validates that $G$ is strictly acyclic:
1. Compute the in-degree $\text{deg}^-(v) = |\{u \in V \mid (u, v) \in E\}|$ for every $v \in V$.
2. Enqueue all root nodes where $\text{deg}^-(v) = 0$.
3. While queue is non-empty:
   - Dequeue node $u$, append $u$ to topological order $L$.
   - For each outgoing neighbor $v$ of $u$: decrement $\text{deg}^-(v)$ by 1. If $\text{deg}^-(v) = 0$, enqueue $v$.
4. **Validation Check:**
   - If $|L| == |V|$, the graph is a valid DAG.
   - If $|L| < |V|$, a circular dependency cycle exists; the engine raises `CPMValidationError` identifying all unresolved nodes.

---

## 3. Forward Pass: Early Dates & Project Makespan

Traversing activities in topological order $L$:
$$ES_j = \begin{cases}
0 & \text{if } Pred(j) = \emptyset \\
\max_{i \in Pred(j)} (EF_i) & \text{otherwise}
\end{cases}$$

$$EF_j = ES_j + D_j$$

The overall project makespan (deterministic working days) is:
$$T_{\text{project}} = \max_{v \in V} (EF_v)$$

---

## 4. Backward Pass: Late Dates

Traversing activities in reverse topological order $L^R$:
$$LF_i = \begin{cases}
T_{\text{project}} & \text{if } Succ(i) = \emptyset \\
\min_{j \in Succ(i)} (LS_j) & \text{otherwise}
\end{cases}$$

$$LS_i = LF_i - D_i$$

---

## 5. Float Quantification & Critical Path Identification

### 5.1 Total Float ($TF$)
Total Float represents the amount of time an activity can be delayed without delaying the project completion date:
$$TF_i = LS_i - ES_i = LF_i - EF_i$$

### 5.2 Free Float ($FF$)
Free Float represents the amount of time an activity can be delayed without delaying the early start of any immediate successor:
$$FF_i = \begin{cases}
T_{\text{project}} - EF_i & \text{if } Succ(i) = \emptyset \\
\min_{j \in Succ(i)} (ES_j) - EF_i & \text{otherwise}
\end{cases}$$
Always satisfying $0 \le FF_i \le TF_i$.

### 5.3 Critical Path
The Critical Path is the contiguous sequence of activities where:
$$TF_i = 0$$
Any delay in an activity on this path translates directly into an identical delay in the project completion date.

---

## 6. Worked Benchmark Example

Consider the 4-task validation network:
- Task A ($D = 5$ days, no predecessors)
- Task B ($D = 3$ days, predecessor: A)
- Task C ($D = 7$ days, predecessor: A)
- Task D ($D = 2$ days, predecessors: B, C)

```
        ┌───► [B] (3d) ───┐
        │                 │
   [A] (5d)               ▼
        │              [D] (2d)  ===> End
        │                 ▲
        └───► [C] (7d) ───┘
```

### Path Comparisons:
- **Path 1:** $A \to B \to D = 5 + 3 + 2 = 10 \text{ days}$
- **Path 2:** $A \to C \to D = 5 + 7 + 2 = 14 \text{ days}$ (Longest Path)

### CPM Calculation Results:
| Task | Duration | ES | EF | LS | LF | Total Float | Free Float | Critical? |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | 5 | 0 | 5 | 0 | 5 | **0** | 0 | **YES** |
| **B** | 3 | 5 | 8 | 9 | 12 | **4** | 4 | NO |
| **C** | 7 | 5 | 12 | 5 | 12 | **0** | 0 | **YES** |
| **D** | 2 | 12 | 14 | 12 | 14 | **0** | 0 | **YES** |

- **Project Makespan:** 14 working days.
- **Critical Path:** `["A", "C", "D"]`.
- **Task B Float:** 4 days of schedule buffer before becoming critical.


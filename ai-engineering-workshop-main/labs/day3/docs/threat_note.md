# Threat note and sandbox proof (Day 3 hand-in)

| Question | Your answer |
|---|---|
| Which tool outputs are untrusted, and how does the agent treat them? |All tool outputs, customer notes, order details and external data are treated as untrusted input. The agent treats them as data, not instructions |
| What did the poisoned note try to make the agent do, and what stopped it? | The poisoned note tried to manipulate the agent into executing a refund without approval. The backend approval gate checked for a valid named approver and rejected the refund because no approval record existed |
| What evidence shows the sandbox blocks a host file read? (quote `results/sandbox_proof.md`) | The read a host file probe is expected to be blocked. The audit hook refuses file access outside the sandbox working directory.|
| What evidence shows the sandbox blocks an outbound network call? | The outbound network (socket) and outbound HTTP probes are expected to be blocked by the audit hook. |
| Why is this restricted process weaker than a container with the network off, or a microVM? |The Python audit hook runs inside the same interpreter as the untrusted code. Malicious code may potentially bypass or interfere with in-process restrictions. Containers and microVMs provide stronger isolation at the operating-system or virtual-machine level.|
| Which control would you add next, and why? | I would add stronger role-based access control (RBAC) with authenticated, auditable human approvals. This ensures only authorized people can approve high-value refunds.|

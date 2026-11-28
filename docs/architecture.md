# Architecture

Ruthon is a closed feedback loop rather than a one-shot command executor.

User Goal -> Planner -> Action Proposal -> Computer Controller -> Perception -> Verifier -> Recovery -> next loop.

Every meaningful action should have an observable outcome. The system should observe, reason, act, observe again, verify, and then recover or continue.

Perception turns pixels into observations. Planning turns goals and state into candidate actions. Computer owns real mouse and keyboard I/O. Verification checks state transitions. Recovery handles failures and unexpected UI. Memory stores useful task information. Agent coordinates the subsystems.

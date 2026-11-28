# Ruthon

A general-purpose autonomous desktop robot.

Ruthon is an experimental agent designed to perceive a computer screen, reason about a user's goal, operate the mouse and keyboard, verify outcomes, recover from failures, and eventually complete multi-step desktop tasks autonomously.

Core loop: See -> Understand -> Plan -> Act -> Observe -> Verify -> Recover -> Continue

Safety is a first-class requirement. Destructive, sensitive, financial, authentication, or otherwise high-impact actions should have explicit confirmation gates.

## Structure

- src/pc_agent/agent.py - main autonomous loop
- src/pc_agent/planner.py - task decomposition
- src/pc_agent/perception.py - screen understanding
- src/pc_agent/computer.py - mouse and keyboard control
- src/pc_agent/actions.py - structured actions
- src/pc_agent/verifier.py - outcome verification
- src/pc_agent/recovery.py - failure recovery
- src/pc_agent/memory.py - agent memory
- src/pc_agent/config.py - runtime configuration
- docs/ - architecture, safety, and roadmap

## Status

Early-stage research / engineering project.
"""Resumable workflow (deck slides 20 and 23). EXERCISE 4 is yours.

A workflow is a list of named steps. After each step, record it in a state file. On a restart, skip the
steps already recorded. Each side effect must run once, even across a crash.
"""
import json
from pathlib import Path


def run_resumable(steps: list[tuple[str, callable]], state_path: Path) -> list[str]:
    """EXERCISE 4: run the named steps in order, resuming from state_path.

    - Read state_path if it exists (it holds {"done": [step names]}); otherwise start with nothing done.
    - For each step not yet done: call its function, then write the updated state to state_path
      BEFORE moving on, so a crash after the call never repeats it.
    - Return the names of the steps that ran in this call.
    """
    # Step 1: Read previously completed steps
    state = read_state(state_path)
    done = state.get("done", [])

    # Track steps executed during this invocation
    ran = []

    # Step 2: Process each workflow step
    for step_name, step_function in steps:

        # Skip already completed steps
        if step_name in done:
            continue

        # Execute the step
        step_function()

        # Record the completed step
        done.append(step_name)

        # Step 3: Save checkpoint immediately
        state_path.parent.mkdir(parents=True, exist_ok=True)

        state_path.write_text(
            json.dumps({"done": done}, indent=2),
            encoding="utf-8"
        )

        ran.append(step_name)

    # Step 4: Return steps executed in this call
    return ran



def read_state(state_path: Path) -> dict:
    """Given: the state file, or an empty state."""
    return json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {"done": []}

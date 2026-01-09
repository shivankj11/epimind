# MVP Multi-Agent System

This repo simulates a team of AI agents (e.g., frontend, backend, designer) collaborating to plan and break down complex software development tasks. The system takes a high-level user request and orchestrates a multi-step process of task generation, peer review, and iterative refinement to produce a detailed set of subtasks and then write code / text for each subtask.

## Structure

1.  **Initialization**: A team of specialized AI agents is instantiated, each with a specific role (e.g., frontend developer, backend developer).

2.  **Initial Task Breakdown**: Given a user-provided task (e.g., "Create a user authentication flow"), each agent proposes an initial high-level subtask from its own perspective.

3.  **Iterative Refinement Loop**: The system enters a series of refinement rounds where agents collaborate to improve the subtasks:
    *   **Peer Review**: Each agent reviews the subtasks proposed by all other agents and publishes feedback to a shared `ResultBoard`.
    *   **Refinement**: Each agent reads the collective feedback from the board and refines its own subtask.

4.  **Task Execution**: After the refinement phase, each agent is prompted to execute its final subtask, producing code or documents as output.

5.  **Final Output**: The final results from all agents are collected and can be saved to an output file.

## Project Structure

```
.gitignore
agents.py         # Defines the core Agent class and its interaction with the LLM API
plan.txt          # A planning document for the project's architecture
prompts.py        # Contains all prompts used by the agents for various stages
run.py            # The main entry point to run the agent simulation
task_system.py    # Implements the TaskQueue and ResultBoard for agent communication
```

## How to Run

Run the `run.py` script with the task you want the agents to work on.

    ```bash
    python run.py "Your task description here" --verbosity 2
    ```

### Command-Line Arguments

*   `user_task` (required): A string describing the task for the agents.
*   `--verbosity` or `-v` (optional): Sets the logging level.
    *   `0`: No output.
    *   `1`: (Default) Shows final results.
    *   `2`: Shows all debug information, including agent discussions and refinement steps.
*   `--output-file` or `-o` (optional): Path to a file where the final results will be saved.

## TODO

* add more discussion using the `ResultBoard`.
* more flexibility in agent responses
* refinement should be iterative until consensus
* implement multithreading
* use the queue to allow for reviews

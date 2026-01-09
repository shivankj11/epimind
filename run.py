from agents import *
from prompts import *
from task_system import ResultBoard
from loguru import logger
import sys
import argparse

agent_descriptions = [
    ('frontend', """You are a frontend engineering agent."""),
    ('backend', """You are a backend engineering agent."""),
    ('designer', """You are a designer / UI agent."""),
]

def instantiate_agents() -> list[Agent]:
    agents = []
    logger.debug('Agents instantiated:')
    for name, description in agent_descriptions:
        agent = Agent(name, description)
        agents.append(agent)
        logger.debug(f'\t{agent}')
    return agents


def run(user_task: str, output_file: str = None):
    agents = instantiate_agents()
    board = ResultBoard()

    # generate initial subtasks
    initial_subtasks = {}
    user_task_prompt = initial_task_prompt(user_task)
    logger.debug("\n--- Initial Subtasks ---")
    for agent in agents:
        try:
            response = agent.message(user_task_prompt)
            initial_subtasks[agent.name] = response['text']
            logger.debug(f'{agent}: {response["text"]}')
        except Exception as e:
            logger.warning(f'Failed - agent {agent}: {str(e)}')
            continue

    # refinement
    for i in range(3):
        logger.debug(f"\n--- Refinement Round {i + 1} / 3 ---")
        # agents review subtasks
        context = [f"{agent}: {task}" for agent, task in initial_subtasks.items()]
        for agent in agents:
            try:
                response = agent.message(review_prompt(context))
                board.publish(response['text'])
                logger.debug(f'{agent} feedback: {response["text"]}')
            except Exception as e:
                logger.warning(f'Failed review - agent {agent}: {str(e)}')
                continue
        # agents refine subtasks
        context = board.snapshot()
        for agent in agents:
            if agent.name not in initial_subtasks:
                continue
            try:
                response = agent.message(refinement_prompt(context))
                initial_subtasks[agent.name] = response['text']
                logger.debug(f'{agent} refined subtask: {response["text"]}')
            except Exception as e:
                logger.warning(f'Failed refinement for agent {agent}: {str(e)}')
                continue
        board.clear()
    
    # have all agents complete their subtasks
    board.clear()
    logger.debug("\n--- Getting Final Responses ---")
    for agent in agents:
        final = agent.message(final_task_prompt)
        if 'text' in final:
            if 'description' in final:
                board.publish(f'{agent}: Agent final result:\n' + final['text'] + '\n\nDescription: ' + final['description'])
            else:
                board.publish(f'{agent}: Agent final result:\n' + final['text'])
        logger.debug(f'{agent} posted final result to board.')

    logger.debug("\n--- Final Results ---")
    final_results = board.snapshot()
    for item in final_results:
        logger.debug(item)

    if output_file:
        try:
            with open(output_file, 'w') as f:
                f.write(f"# Task: {user_task}\n\n")
                f.write("\n\n---\n\n".join(final_results))
            logger.info(f"\nFinal results successfully written to {output_file}")
        except Exception as e:
            logger.error(f"\nFailed to write results to {output_file}: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("user_task", help="The user task to be executed.")
    parser.add_argument("-v", "--verbosity", type=int, choices=[0, 1, 2], default=1,
                        help="Set the verbosity level: 0 for no output, 1 for final results, 2 for all debug info.")
    parser.add_argument("-o", "--output-file", type=str, default=None, help="Path to the output file to save the final results.")
    args = parser.parse_args()

    logger.remove()
    if args.verbosity == 1:
        logger.add(sys.stderr, level="INFO", format="{message}")
    elif args.verbosity >= 2:
        logger.add(sys.stderr, level="DEBUG", format="{message}")

    run(args.user_task, args.output_file)

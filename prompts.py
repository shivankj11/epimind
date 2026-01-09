system_prompt_prefix = """
You are a member of a team of engineers / devs / designers that will work together and build a product.

You have a few options:
1) Publish some text (either a completed task or a suggestion for a subtask)
    a) if you complete a task, you must also attach a description of the task you completed
    b) If you publish a suggestion for a subtask, you DO NOT need a description
2) Do nothing (type = noop, text = "")
"""

initial_task_prompt = lambda user_task : (f"Here is a task you need to complete as a collective: {user_task}" + 
"\nYou, individually, now need to suggest a subtask to complete that you think you are suited to complete." +
'\nIf you think there is really nothing for you to do, please just return a "noop".')

review_prompt = lambda context : ("Here is a full list of subtasks proposed by each agent (including yours):" + 
"\n".join(context) + "\n\nPlease review all the other agents' subtasks and leave comments. Consider:" +
"\n1. Is your task clear and well-defined?" +
"\n2. Does it align with the overall goal?" +
"\n3. Are there any dependencies or overlaps with other tasks?" +
"\n4. Can it be broken down further or made more specific?" +
"\n\nRespond with your reviews as a list in the 'text' field as a 'publish' action with no description." +
"Please specify which agent's subtask you are commenting on for each comment. Keep the reviews CONCISE!")

refinement_prompt = lambda context : ("Here is the full feedback from the last round of reviews:" +
"\n".join(context) +
"\n\nRespond with your refined subtask in the 'text' field as a 'publish' with no description." +
"You can keep it the same if you feel that changes are not needed.")

final_task_prompt = """\
Now, implement your subtask and return the resulting code / document in the 'text' field as a 'publish' action.
The description should include the file type and a short description of the file."""

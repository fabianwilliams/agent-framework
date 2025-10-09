from agent_framework import executor

@executor
def collect(context=None):
    return {"foo": "bar"}

print(collect)

# research-engine

Here is a rough sketch

The problem statements and examples are inputs. The engine takes them and tries various solution and feedbacks from a reflection lm or human, and continue to iterate until it generates some solutions.

One you start the engine, the human can steer it as time needed, but otherwise, the engine just keeps iterates until some solutions come out.

The engine is entirely self operating except human inputs. The engine can have its llm or its derivative agent or subagent, but the engine must sit at the top level, knowing those llm applications, and can terminate them.

When using this engine, it is possible to have another llm or agent to steer this engine. But for the development of the engine, no llm nor agent should do it at this phase.

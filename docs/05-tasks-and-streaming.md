# Lesson 5: Tasks and streaming

A **Message** suits a quick answer. A **Task** suits work that takes time or can fail.

## Task states

```
SUBMITTED ──> WORKING ──┬──> COMPLETED
                        ├──> FAILED
                        ├──> CANCELED
                        ├──> REJECTED
                        └──> INPUT_REQUIRED / AUTH_REQUIRED  (paused, waiting)
```

On the wire each has the prefix `TASK_STATE_`. Completed, failed, canceled and rejected
are final. For follow-up work, start a new task with the same `contextId`.

## Run it

```bash
python examples/04_task_agent.py          # terminal 1
python examples/05_streaming_client.py    # terminal 2
```

```
task created  : TASK_STATE_SUBMITTED
status update : TASK_STATE_WORKING
artifact      : 5 words
status update : TASK_STATE_COMPLETED
```

## In the code

```python
task = new_task_from_user_message(context.message)
await event_queue.enqueue_event(task)              # publish the task first
updater = TaskUpdater(event_queue, task.id, task.context_id)
await updater.start_work()
await updater.add_artifact([new_text_part("5 words")])
await updater.complete()
```

Status says **how the work is going**. Artifacts carry **what it produced**.

## Streaming

The card must say `streaming=True`. Updates then arrive as Server-Sent Events over one
open connection. For very long jobs, A2A also offers push notifications: the server
calls a webhook you provide. This tutorial does not implement them.

## Try this

Make the counter fail when the text is empty, using `updater.failed(...)`.

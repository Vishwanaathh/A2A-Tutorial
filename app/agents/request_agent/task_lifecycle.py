"""The request agent's A2A Task lifecycle: submitted, working, then completed (with an
artifact) or failed."""

from a2a.helpers import new_task_from_user_message, new_text_message, new_text_part
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.tasks import TaskUpdater

from app.shared.events import emit


class RequestTaskLifecycle(AgentExecutor):
    async def work(self, context: RequestContext) -> str:
        """agent.py implements this and returns the answer."""
        raise NotImplementedError

    async def execute(self, context: RequestContext, event_queue: EventQueue):
        task = context.current_task
        if task is None:
            task = new_task_from_user_message(context.message)
            await event_queue.enqueue_event(task)
        updater = TaskUpdater(event_queue, task.id, task.context_id)
        await updater.start_work()
        try:
            answer = await self.work(context)
        except Exception as error:
            emit("error", task.context_id, text=f"Request agent: {error}")
            await updater.failed(new_text_message(str(error), context_id=task.context_id, task_id=task.id))
            return
        await updater.add_artifact([new_text_part(answer)], name="ticket-outcome")
        await updater.complete()

    async def cancel(self, context: RequestContext, event_queue: EventQueue):
        await TaskUpdater(event_queue, context.task_id, context.context_id).cancel()

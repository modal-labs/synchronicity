import asyncio
import pytest

from synchronicity.async_utils import Runner


def test_runner_cancels_leftover_tasks():
    events = []

    async def background():
        try:
            await asyncio.sleep(10)
        finally:
            await asyncio.sleep(0)
            events.append("cleanup")

    async def main():
        asyncio.create_task(background())
        await asyncio.sleep(0)

    with Runner() as runner:
        runner.run(main())

    assert events == ["cleanup"]


def test_runner_reports_leftover_task_cleanup_errors():
    async def background():
        try:
            await asyncio.sleep(10)
        finally:
            raise ValueError("cleanup failed")

    async def main():
        asyncio.create_task(background())
        await asyncio.sleep(0)

    contexts = []
    with Runner() as runner:
        runner.run(main())
        runner._loop.set_exception_handler(lambda loop, context: contexts.append(context))

    assert len(contexts) == 1
    assert contexts[0]["message"] == "unhandled exception during asyncio.run() shutdown"
    assert isinstance(contexts[0]["exception"], ValueError)


def test_runner_cancels_leftover_tasks_when_body_raises():
    events = []

    async def background():
        try:
            await asyncio.sleep(10)
        finally:
            events.append("cleanup")

    async def main():
        asyncio.create_task(background())
        await asyncio.sleep(0)

    with pytest.raises(RuntimeError, match="body"):
        with Runner() as runner:
            runner.run(main())
            raise RuntimeError("body")

    assert events == ["cleanup"]

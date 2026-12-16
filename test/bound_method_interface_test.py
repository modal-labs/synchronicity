import pytest

from synchronicity.async_wrap import is_coroutine_function_follow_wrapped
from synchronicity.interface import Interface
from synchronicity.synchronizer import SYNCHRONIZER_ATTR, TARGET_INTERFACE_ATTR


class _Api:
    async def instance_method(self):
        return "instance"

    @classmethod
    async def class_method(cls):
        return "class"


@pytest.mark.parametrize(
    "method_name,use_instance",
    [("instance_method", True), ("class_method", True), ("class_method", False)],
)
def test_bound_method_and_aio_target_interfaces(synchronizer, method_name, use_instance):
    BlockingApi = synchronizer.create_blocking(_Api)
    target = BlockingApi() if use_instance else BlockingApi
    bound = getattr(target, method_name)

    assert getattr(bound, TARGET_INTERFACE_ATTR) == Interface.BLOCKING
    assert getattr(bound, SYNCHRONIZER_ATTR) is synchronizer
    assert is_coroutine_function_follow_wrapped(bound) is False

    assert getattr(bound.aio, TARGET_INTERFACE_ATTR) == Interface._ASYNC_WITH_BLOCKING_TYPES
    assert getattr(bound.aio, SYNCHRONIZER_ATTR) is synchronizer
    assert is_coroutine_function_follow_wrapped(bound.aio) is True

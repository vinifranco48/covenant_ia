from framework.tracing.models import Trace


class TraceCollector:
    def __init__(self):
        self.trace = Trace()

    def record(self, name: str, data: dict | None = None) -> None:
        self.trace.add(name=name, data=data)

    def get_trace(self) -> Trace:
        return self.trace

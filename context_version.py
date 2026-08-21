class ContextVersionManager:
    """Manage context snapshot versions."""

    def __init__(self):
        self.versions: dict[str, int] = {}

    def next_version(
        self,
        task_id: str,
    ) -> int:

        current_version = self.versions.get(
            task_id,
            0,
        )

        next_version = current_version + 1

        self.versions[task_id] = next_version

        return next_version
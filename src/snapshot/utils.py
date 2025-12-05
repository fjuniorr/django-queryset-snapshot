# Source - https://stackoverflow.com/a
# Posted by Zags, modified by community. See post 'Timeline' for change history
# Retrieved 2025-11-19, License - CC BY-SA 4.0

from itertools import chain
from typing import List

from deepdiff import DeepDiff
from django.db.models.query import QuerySet

def to_dict(instance):
    opts = instance._meta
    data = {}
    for f in chain(opts.concrete_fields, opts.private_fields):
        data[f.name] = f.value_from_object(instance)
    for f in opts.many_to_many:
        data[f.name] = [i.id for i in f.value_from_object(instance)]
    return data

class Snapshot:
    def __init__(self) -> None:
        self._tracked: dict[str, QuerySet] = {}
        self.snapshots: list[dict[str, list[dict]]] = []

    def track(self, name: str, queryset: QuerySet) -> None:
        """Track the given queryset for changes over time."""
        if not isinstance(queryset, QuerySet):
            raise TypeError("queryset must be a Django QuerySet instance")
        self._tracked[name] = queryset

    def snapshot(self) -> dict[str, list[dict]]:
        """Take a snapshot of the current state of the tracked querysets storing them as a list of dicts."""
        current = {}
        for name, queryset in self._tracked.items():
            fresh_queryset = queryset.all()
            current[name] = [to_dict(instance) for instance in fresh_queryset]
        self.snapshots.append(current)
        return current

    def diff(self) -> List[DeepDiff]:
        """Return DeepDiff output comparing sequential snapshots."""
        if len(self.snapshots) < 2:
            return []

        diffs: List[DeepDiff] = []
        for previous, current in zip(self.snapshots, self.snapshots[1:]):
            diffs.append(DeepDiff(previous, current, verbose_level=2))

        return diffs

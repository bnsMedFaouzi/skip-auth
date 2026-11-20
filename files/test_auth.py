import json
from pathlib import Path


class JsonObjectWriter:
    """Write a JSON object incrementally, without keeping everything in memory."""

    def __init__(self, path, indent=2):
        self.path = Path(path)
        self.indent = indent
        self._file = None
        self._first = True

    def __enter__(self):
        self._file = self.path.open("w", encoding="utf-8")
        self._file.write("{")
        return self

    def _write_pair(self, key, value):
        separator = "\n" if self._first else ",\n"
        key_json = json.dumps(str(key), ensure_ascii=False)
        value_json = json.dumps(value, ensure_ascii=False, indent=self.indent)
        # Indent the value so it lines up under its key
        value_json = value_json.replace("\n", "\n" + " " * self.indent)
        self._file.write(f"{separator}{' ' * self.indent}{key_json}: {value_json}")
        self._first = False

    def write(self, data):
        """Write every key/value pair of a dict, e.g. {"alice": {...}}."""
        for key, value in data.items():
            self._write_pair(key, value)

    def write_items(self, dicts):
        """Write several dicts in a row (list, generator...)."""
        for data in dicts:
            self.write(data)

    def __exit__(self, *exc):
        self._file.write("\n}\n" if not self._first else "}\n")
        self._file.close()

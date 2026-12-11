import json
from pathlib import Path


class JsonReportWriter:
    """Stream a {"data": [...], "extract": {...}} file without keeping it in memory.

    Write all the data items first, then the extract pairs.
    """

    def __init__(self, path, indent=2):
        self.path = Path(path)
        self.indent = indent
        self._section = None  # "data", then "extract"
        self._count = 0       # items written in the current section

    def __enter__(self):
        self._file = self.path.open("w", encoding="utf-8")
        self._open_section("data", "[")
        return self

    def write_data(self, item):
        """Add one item to the "data" list."""
        if self._section != "data":
            raise RuntimeError("data must be written before extract")
        self._write_entry(self._dump(item, level=2))

    def write_extract(self, pairs):
        """Add the key/value pairs of a dict to the "extract" object."""
        if self._section == "data":
            self._close_section("]")
            self._open_section("extract", "{")
        for key, value in pairs.items():
            key = json.dumps(str(key), ensure_ascii=False)
            self._write_entry(f"{key}: {self._dump(value, level=2)}")

    def __exit__(self, exc_type, exc, tb):
        """Close the open sections. On error, delete the file."""
        try:
            if exc_type is None:
                if self._section == "data":
                    self.write_extract({})  # always write "extract", even empty
                self._close_section("}")
                self._file.write("\n}\n")
        finally:
            self._file.close()
            if exc_type is not None:
                self.path.unlink(missing_ok=True)

    def _open_section(self, name, bracket):
        prefix = "{" if name == "data" else ","
        self._file.write(f'{prefix}\n{" " * self.indent}"{name}": {bracket}')
        self._section, self._count = name, 0

    def _close_section(self, bracket):
        self._file.write(f"\n{' ' * self.indent}{bracket}" if self._count else bracket)

    def _write_entry(self, text):
        separator = "\n" if self._count == 0 else ",\n"
        self._file.write(f"{separator}{' ' * self.indent * 2}{text}")
        self._count += 1

    def _dump(self, value, level):
        """JSON text of `value`, indented to sit at the given nesting level."""
        text = json.dumps(value, ensure_ascii=False, indent=self.indent)
        return text.replace("\n", "\n" + " " * self.indent * level)

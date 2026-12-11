import json
from pathlib import Path


class JsonReportWriter:
    """Stream a {"data": {...}, "extract": {...}} file without keeping it in memory.

    Write all the data pairs first, then the extract pairs.
    """

    def __init__(self, path, indent=2):
        self.path = Path(path)
        self.indent = indent
        self._section = None  # "data", then "extract"
        self._count = 0       # pairs written in the current section

    def __enter__(self):
        self._file = self.path.open("w", encoding="utf-8")
        self._open_section("data")
        return self

    def write_data(self, pairs):
        """Add the key/value pairs of a dict to the "data" object."""
        if self._section != "data":
            raise RuntimeError("data must be written before extract")
        self._write_pairs(pairs)

    def write_extract(self, pairs):
        """Add the key/value pairs of a dict to the "extract" object."""
        if self._section == "data":
            self._close_section()
            self._open_section("extract")
        self._write_pairs(pairs)

    def __exit__(self, exc_type, exc, tb):
        """Close the open sections. On error, delete the file."""
        try:
            if exc_type is None:
                self.write_extract({})  # opens "extract" if it was never written
                self._close_section()
                self._file.write("\n}\n")
        finally:
            self._file.close()
            if exc_type is not None:
                self.path.unlink(missing_ok=True)

    def _open_section(self, name):
        prefix = "{" if name == "data" else ","
        self._file.write(f'{prefix}\n{" " * self.indent}"{name}": {{')
        self._section, self._count = name, 0

    def _close_section(self):
        self._file.write(f"\n{' ' * self.indent}}}" if self._count else "}")

    def _write_pairs(self, pairs):
        pad = " " * self.indent * 2
        for key, value in pairs.items():
            key = json.dumps(str(key), ensure_ascii=False)
            value = json.dumps(value, ensure_ascii=False, indent=self.indent)
            separator = "\n" if self._count == 0 else ",\n"
            self._file.write(f"{separator}{pad}{key}: " + value.replace("\n", "\n" + pad))
            self._count += 1

import json
from pathlib import Path


class JsonObjectWriter:
    """Stream a JSON object to a new file, without keeping it in memory.

    Pairs can also be added at the top (e.g. metadata) at any time: space is
    reserved after "{" and filled on exit, so no data is ever copied.
    """

    def __init__(self, path, reserved_bytes=4096, indent=2):
        self.path = Path(path)
        self.reserved_bytes = reserved_bytes  # room for the "start" pairs
        self.indent = indent
        self._head = {}   # "start" pairs, written on exit
        self._count = 0   # "end" pairs written so far

    def __enter__(self):
        self._file = self.path.open("w", encoding="utf-8")
        self._file.write("{" + " " * self.reserved_bytes)  # spaces are valid JSON
        return self

    def write(self, data, position="end"):
        """Add the pairs of `data`: at the "end" (written now) or the "start" (written on exit)."""
        if position == "start":
            self._head.update(data)
        elif position == "end":
            for pair in self._pairs(data):
                self._file.write(("\n" if self._count == 0 else ",\n") + pair)
                self._count += 1
        else:
            raise ValueError('position must be "start" or "end"')

    def write_items(self, dicts, position="end"):
        """Write each dict of an iterable (list, generator...)."""
        for data in dicts:
            self.write(data, position)

    def __exit__(self, exc_type, exc, tb):
        """Close the object and fill the reserved space. On error, delete the file."""
        ok = False
        try:
            if exc_type is None:
                self._file.write("\n}\n" if self._count else "}\n")
                self._file.close()
                self._write_head()
                ok = True
        finally:
            self._file.close()
            if not ok:
                self.path.unlink(missing_ok=True)

    def _pairs(self, data):
        """Yield each pair of `data` as indented JSON text."""
        pad = " " * self.indent
        for key, value in data.items():
            key = json.dumps(str(key), ensure_ascii=False)
            value = json.dumps(value, ensure_ascii=False, indent=self.indent)
            yield f"{pad}{key}: " + value.replace("\n", "\n" + pad)

    def _write_head(self):
        """Write the "start" pairs over the reserved spaces."""
        if not self._head:
            return
        text = "\n" + ",\n".join(self._pairs(self._head)) + ("," if self._count else "")
        data = text.encode("utf-8")
        if len(data) > self.reserved_bytes:
            raise ValueError(f"start pairs need {len(data)} bytes, only {self.reserved_bytes} reserved")
        with self.path.open("r+b") as f:
            f.seek(1)  # right after "{"
            f.write(data)

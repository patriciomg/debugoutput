# debugoutput

A small, colorful console debug logger for Python. Each line shows the **real
call site** — module, calling function, and line number — so you can see *where*
a value came from at a glance:

```
[   my_module|my_function:133] <class 'str'> bar
```

- Caller detection works at **any call depth** (it skips the logger's own frames
  by source file, not by a fixed number of stack hops).
- Colored levels: `info`, `data`, `status`, `success`, `error`, `warn`/`warning`.
- Optional value **type** display and **timestamps**.
- Colors auto-disable when output isn't a terminal, and honor the
  [`NO_COLOR`](https://no-color.org/) environment variable.
- Zero dependencies, stdlib only.

## Install

```bash
pip install debugoutput
```

Or, for local development:

```bash
git clone https://github.com/patriciomg/debugoutput.git debugoutput
cd debugoutput
pip install -e .
```

## Usage

```python
from debugoutput import DebugOutput

d = DebugOutput()

d.info("hello")                 # white
d.success("done")               # green
d.warn("careful")               # yellow
d.error("boom")                 # red
d.status("working")             # cyan
d.data({"k": 1})                # violet, shows type by default

foo = "bar"
d.info(foo, show_type=True)     # also prints <class 'str'>
```

Output:

```
[          __main__|<module>: 5] hello
[          __main__|<module>: 6] done
...
```

### Options

```python
DebugOutput(
    tag_width=25,        # width of the "module|method" tag; longer tags are truncated
    method_padding=20,   # reserved
    silent=False,        # True -> suppress all output
    show_timestamp=False # True -> prepend a timestamp to each line
)
```

### Call the instance directly

```python
d = DebugOutput()
d("a", "b", "c")   # logs each arg with its type
d()                # logs just the call-site location
```

## Why the call site is always correct

`debugoutput` finds the caller by walking the stack and skipping every frame
whose source file is the logger itself, stopping at the first frame outside.
This means:

- Wrapping a log call in your own helper still reports the right place.
- Deeply nested internal calls never throw off the line number.
- A caller function that happens to be named `info`/`data`/etc. is reported
  correctly (it isn't mistaken for an internal method).

## Development

```bash
pip install -e .
python -m unittest discover -s tests        # or: pytest
python examples/demo.py                      # live JSON-API demo
```

## License

MIT — see [LICENSE](LICENSE).

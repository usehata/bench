# `dev-jinja-feature` with Hata, run 3

**Done** · $0.115 as Claude Code reports it · 23 s · 4 requests · price in tokens 63k

The files of this session: [transcript.jsonl](transcript.jsonl) (the session as Claude Code logged it, without the system prompt and the definitions of tools), [claude.json](claude.json), [cost.json](cost.json), [changes.patch](changes.patch), [check.txt](check.txt).

## The task

```
This is the source of Jinja, the template engine; its tests run with `.venv/bin/python -m pytest -q`. Add two built-ins. (1) A filter `median(value, attribute=None, default=None)`: the median of the numbers of a sequence. For an odd count it is the middle value itself, for an even count the arithmetic mean of the two middle values (so `[4, 1, 3, 2]|median` is `2.5`). With `attribute` the numbers are taken from that attribute or key of each item, the way the `sum` filter does it. For an empty sequence it returns `default`. It must work on any iterable, a generator included, and in an async environment on an async iterable too, like the other filters that go through their input. (2) A test `between(value, low, high)`: true when `low <= value <= high`, both ends included, so `{% if n is between(1, 5) %}` works. Register both with the other built-in filters and tests, give them docstrings in the style of their neighbours, add tests for them to tests/test_filters.py, tests/test_async_filters.py and tests/test_tests.py, and write the change down in CHANGES.rst under a new heading for an unreleased version, naming `median` and `between`. The whole suite must pass.
```

## What it did

**1. hata · code_read**

```
{
 "names": [
  "do_sum",
  "do_min",
  "do_max",
  "sync_do_sum",
  "test_in",
  "FILTERS",
  "TESTS"
 ]
}
```

<details><summary>its answer</summary>

```
src/jinja2/filters.py:1339-1358
@async_variant(sync_do_sum)  # type: ignore
async def do_sum(
    environment: "Environment",
    iterable: "t.Union[t.AsyncIterable[V], t.Iterable[V]]",
    attribute: t.Optional[t.Union[str, int]] = None,
    start: V = 0,  # type: ignore
) -> V:
    rv = start

    if attribute is not None:
        func = make_attrgetter(environment, attribute)
    else:

        def func(x: V) -> V:
            return x

    async for item in auto_aiter(iterable):
        rv += func(item)

    return rv

src/jinja2/filters.py:506-523
@pass_environment
def do_min(
    environment: "Environment",
    value: "t.Iterable[V]",
    case_sensitive: bool = False,
    attribute: t.Optional[t.Union[str, int]] = None,
) -> "t.Union[V, Undefined]":
    """Return the smallest item from the sequence.

    .. sourcecode:: jinja

        {{ [1, 2, 3]|min }}
            -> 1

    :param case_sensitive: Treat upper and lower case strings as distinct.
    :param attribute: Get the object with the min value of this attribute.
    """
    return _min_or_max(environment, value, min, case_sensitive, attribute)

src/jinja2/filters.py:526-543
@pass_environment
def do_max(
    environment: "Environment",
    value: "t.Iterable[V]",
    case_sensitive: bool = False,
    attribute: t.Optional[t.Union[str, int]] = None,
) -> "t.Union[V, Undefined]":
    """Return the largest item from the sequence.

    .. sourcecode:: jinja

        {{ [1, 2, 3]|max }}
            -> 3

    :param case_sensitive: Treat upper and lower case strings as distinct.
    :param attribute: Get the object with the max value of this attribute.
    """
    return _min_or_max(environment, value, max, case_sensitive, attribute)

src/jinja2/filters.py:1312-1336
@pass_environment
def sync_do_sum(
    environment: "Environment",
    iterable: "t.Iterable[V]",
    attribute: t.Optional[t.Union[str, int]] = None,
    start: V = 0,  # type: ignore
) -> V:
    """Returns the sum of a sequence of numbers plus the value of parameter
    'start' (which defaults to 0).  When the sequence is empty it returns
    start.

    It is also possible to sum up only certain attributes:

    .. sourcecode:: jinja

        Total: {{ items|sum(attribute='price') }}

    .. versionchanged:: 2.6
       The ``attribute`` parameter was added to allow summing up over
       attributes.  Also the ``start`` parameter was moved on to the right.
    """
    if attribute is not None:
        iterable = map(make_attrgetter(envi
… (3266 more characters in transcript.jsonl)
```

</details>

**2. Bash**

```
head -20 CHANGES.rst; grep -n "sum" tests/test_async_filters.py | head; grep -n "^def test_\|^class\|^import\|^from" tests/test_tests.py | head -20
```

<details><summary>its answer</summary>

```
.. currentmodule:: jinja2

Version 3.1.6
-------------

Released 2025-03-05

-   The ``|attr`` filter does not bypass the environment's attribute lookup,
    allowing the sandbox to apply its checks. :ghsa:`cpwx-vrp4-4pq7`


Version 3.1.5
-------------

Released 2024-12-21

-   The sandboxed environment handles indirect calls to ``str.format``, such as
    by passing a stored reference to a filter that calls its argument.
    :ghsa:`q2x7-8rv6-6q7h`
-   Escape template name before formatting it into error messages, to avoid
217:    tmpl = env_async.from_string('{{ items()|map("int")|sum }}')
221:def test_map_sum(env_async):  # async map + async filter
222:    tmpl = env_async.from_string('{{ [[1,2], [3], [4,5,6]]|map("sum")|list }}')
238:def test_sum(env_async, items):
239:    tmpl = env_async.from_string("""{{ items()|sum }}""")
244:def test_sum_attributes(env_async, items):
245:    tmpl = env_async.from_string("""{{ items()|sum('value') }}""")
249:def test_sum_attributes_nested(env_async):
250:    tmpl = env_async.from_string("""{{ values|sum('real.value') }}""")
263:def test_sum_attributes_tuple(env_async):
1:import pytest
2:from markupsafe import Markup
4:from jinja2 import Environment
5:from jinja2 import TemplateAssertionError
6:from jinja2 import TemplateRuntimeError
9:class MyDict(dict):
13:class TestTestsCase:
213:def test_name_undefined(env):
218:def test_name_undefined_in_if(env):
226:def test_is_filter(env):
231:def test_is_test(env):
```

</details>

**3. Bash**

```
sed -n 225,250p tests/test_async_filters.py; grep -n "def test_sum" -B3 -A8 tests/test_filters.py | head -30; grep -n "^import\|^from\|async_variant\|auto_aiter" src/jinja2/filters.py | head -40
```

<details><summary>its answer</summary>

```
@mark_dualiter("users", make_users)
def test_attribute_map(env_async, users):
    tmpl = env_async.from_string('{{ users()|map(attribute="name")|join("|") }}')
    assert tmpl.render(users=users) == "john|jane|mike"


def test_empty_map(env_async):
    tmpl = env_async.from_string('{{ none|map("upper")|list }}')
    assert tmpl.render() == "[]"


@mark_dualiter("items", lambda: [1, 2, 3, 4, 5, 6])
def test_sum(env_async, items):
    tmpl = env_async.from_string("""{{ items()|sum }}""")
    assert tmpl.render(items=items) == "21"


@mark_dualiter("items", lambda: [{"value": 23}, {"value": 1}, {"value": 18}])
def test_sum_attributes(env_async, items):
    tmpl = env_async.from_string("""{{ items()|sum('value') }}""")
    assert tmpl.render(items=items)


def test_sum_attributes_nested(env_async):
    tmpl = env_async.from_string("""{{ values|sum('real.value') }}""")
419-        tmpl = env.from_string("""{{ ['<foo>', '<bar>']|first|upper|escape }}""")
420-        assert tmpl.render() == "&lt;FOO&gt;"
421-
422:    def test_sum(self, env):
423-        tmpl = env.from_string("""{{ [1, 2, 3, 4, 5, 6]|sum }}""")
424-        assert tmpl.render() == "21"
425-
426:    def test_sum_attributes(self, env):
427-        tmpl = env.from_string("""{{ values|sum('value') }}""")
428-        assert tmpl.render(values=[{"value": 23}, {"value": 1}, {"value": 18}]) == "42"
429-
430:    def test_sum_attributes_nested(self, env):
431-        tmpl = env.from_string("""{{ values|sum('real.value') }}""")
432-        assert (
433-            tmpl.render(
434-                values=[
435-                    {"real": {"value": 23}},
436-                    {"real": {"value": 1}},
437-                    {"real": {"value": 18}},
438-                ]
--
440-            == "42"
441-        )
442-
443:    def test_sum_attributes_tuple(self, env):
444-        tmpl = env.from_string("""{{ values.items()|sum('1') }}""")
445-        assert tmpl.render(values={"foo": 23, "bar": 1, "baz": 18}) == "42"
446-
447-    def test_abs(self, env):
448-        tmpl = env.from_string("""{{ -1|abs }}|{{ 1|abs }}""")
3:import math
4:import random
5:import re
6:import typing
7:import typing as t
8:from collections import abc
9:from inspect import getattr_static
10:from itertools import chain
11:from itertools import groupby
13:from markupsafe import escape
14:from markupsafe import Markup
15:from markupsafe import soft_str
17:from .async_utils import async_variant
18:from .async_utils import auto_aiter
19:from
… (1170 more characters in transcript.jsonl)
```

</details>

**4. Bash**

```
python3 - <<'EOF'
p='src/jinja2/filters.py'
s=open(p).read()
new='''def _median_of(values: t.List[t.Any], default: t.Any) -> t.Any:
    if not values:
        return default

    values.sort()
    mid, odd = divmod(len(values), 2)

    if odd:
        return values[mid]

    return (values[mid - 1] + values[mid]) / 2


@pass_environment
def sync_do_median(
    environment: "Environment",
    value: "t.Iterable[V]",
    attribute: t.Optional[t.Union[str, int]] = None,
    default: t.Any = None,
) -> t.Any:
    """Return the median of a sequence of numbers. For an odd count this
    is the middle value, for an even count it is the mean of the two
    middle values. When the sequence is empty it returns ``default``.

    .. sourcecode:: jinja

        {{ [4, 1, 3, 2]|median }}
            -> 2.5

    It is also possible to take the numbers from an attribute:

    .. sourcecode:: jinja

        Median price: {{ items|median(attribute='price') }}

    :param attribute: Get the numbers from this attribute or key of
        each item.
    :param default: Value to return for an empty sequence.

    .. versionadded:: 3.2
    """
    if attribute is not None:
        value = map(make_attrgetter(environment, attribute), value)

    return _median_of(list(value), default)


@async_variant(sync_do_median)  # type: ignore
async def do_median(
    environment: "Environment",
    value: "t.Union[t.AsyncIterable[V], t.Iterable[V]]",
    attribute: t.Optional[t.Union[str, int]] = None,
    def
… (3714 more characters in transcript.jsonl)
```

<details><summary>its answer</summary>

```
........................................................................ [ 54%]
........................................................................ [ 62%]
........................................................................ [ 70%]
........................................................................ [ 78%]
........................................................................ [ 86%]
........................................................................ [ 94%]
.......................................................                  [100%]
919 passed in 1.24s
```

</details>

> I added the `median` filter and the `between` test, and the whole suite passes (919 tests).
>
> - **`median`** is in `src/jinja2/filters.py`, registered in `FILTERS`. It has a sync and an async variant, so it takes generators and async iterables. `[4, 1, 3, 2]|median` gives `2.5`. `attribute` works as it does for `sum`, and an empty sequence returns `default`.
> - **`between`** is in `src/jinja2/tests.py`, registered in `TESTS`. It includes both ends, so `{% if n is between(1, 5) %}` works.
> - **Docstrings** follow the neighbouring filters and tests.
> - **Tests:** I added them to `tests/test_filters.py`, `tests/test_async_filters.py` and `tests/test_tests.py`.
> - **`CHANGES.rst`:** a new "Version 3.2.0 / Unreleased" entry names both. I picked 3.2.0 and used the same number in the `versionadded` notes; change both if you prefer another number.
>
> An odd-length median returns the middle value unchanged, so `[3, 1, 2]` gives `2`. An even-length median is always a float, so `[5, 1, 9, 7]` gives `6.0`.
>
> I haven't committed anything.

## What the check said

```
........................................................................ [  7%]
........................................................................ [ 15%]
........................................................................ [ 23%]
........................................................................ [ 31%]
........................................................................ [ 38%]
........................................................................ [ 46%]
........................................................................ [ 54%]
........................................................................ [ 62%]
........................................................................ [ 69%]
........................................................................ [ 77%]
........................................................................ [ 85%]
........................................................................ [ 93%]
...............................................................          [100%]
927 passed in 0.92s
```

## What it changed

```diff
diff --git a/CHANGES.rst b/CHANGES.rst
index 2844c4c..d4685e6 100644
--- a/CHANGES.rst
+++ b/CHANGES.rst
@@ -1,5 +1,16 @@
 .. currentmodule:: jinja2
 
+Version 3.2.0
+-------------
+
+Unreleased
+
+-   Add the ``median`` filter, which returns the median of a sequence of
+    numbers, optionally taken from an ``attribute``, with a ``default`` for an
+    empty sequence. It supports async iterables.
+-   Add the ``between`` test, which checks ``low <= value <= high``.
+
+
 Version 3.1.6
 -------------
 
diff --git a/src/jinja2/filters.py b/src/jinja2/filters.py
index 2bcba4f..db3fb3b 100644
--- a/src/jinja2/filters.py
+++ b/src/jinja2/filters.py
@@ -1365,6 +1365,69 @@ def sync_do_list(value: "t.Iterable[V]") -> "t.List[V]":
     return list(value)
 
 
+def _median_of(values: t.List[t.Any], default: t.Any) -> t.Any:
+    if not values:
+        return default
+
+    values.sort()
+    mid, odd = divmod(len(values), 2)
+
+    if odd:
+        return values[mid]
+
+    return (values[mid - 1] + values[mid]) / 2
+
+
+@pass_environment
+def sync_do_median(
+    environment: "Environment",
+    value: "t.Iterable[V]",
+    attribute: t.Optional[t.Union[str, int]] = None,
+    default: t.Any = None,
+) -> t.Any:
+    """Return the median of a sequence of numbers. For an odd count this
+    is the middle value, for an even count it is the mean of the two
+    middle values. When the sequence is empty it returns ``default``.
+
+    .. sourcecode:: jinja
+
+        {{ [4, 1, 3, 2]|median }}
+            -> 2.5
+
+    It is also possible to take the numbers from an attribute:
+
+    .. sourcecode:: jinja
+
+        Median price: {{ items|median(attribute='price') }}
+
+    :param attribute: Get the numbers from this attribute or key of
+        each item.
+    :param default: Value to return for an empty sequence.
+
+    .. versionadded:: 3.2
+    """
+    if attribute is not None:
+        value = map(make_attrgetter(environment, attribute), value)
+
+    return _median_of(list(value), default)
+
+
+@async_variant(sync_do_median)  # type: ignore
+async def do_median(
+    environment: "Environment",
+    value: "t.Union[t.AsyncIterable[V], t.Iterable[V]]",
+    attribute: t.Optional[t.Union[str, int]] = None,
+    default: t.Any = None,
+) -> t.Any:
+    if attribute is not None:
+        func = make_attrgetter(environment, attribute)
+        values = [func(item) async for item in auto_aiter(value)]
+    else:
+        values = [item async for item in auto_aiter(value)]
+
+    return _median_of(values, default)
+
+
 @async_variant(sync_do_list)  # type: ignore
 async def do_list(value: "t.Union[t.AsyncIterable[V], t.Iterable[V]]") -> "t.List[V]":
     return await auto_to_list(value)
@@ -1844,6 +1907,7 @@ FILTERS = {
     "map": do_map,
     "min": do_min,
     "max": do_max,
+    "median": do_median,
     "pprint": do_pprint,
     "random": do_random,
     "reject": do_reject,
diff --git a/src/jinja2/tests.py b/src/jinja2/tests.py
index 1a59e37..0112bf5 100644
--- a/src/jinja2/tests.py
+++ b/src/jinja2/tests.py
@@ -213,6 +213,18 @@ def test_in(value: t.Any, seq: t.Container[t.Any]) -> bool:
     return value in seq
 
 
+def test_between(value: t.Any, low: t.Any, high: t.Any) -> bool:
+    """Check if value is between low and high, both ends included.
+
+    .. sourcecode:: jinja
+
+        {% if n is between(1, 5) %}...{% endif %}
+
+    .. versionadded:: 3.2
+    """
+    return bool(low <= value <= high)
+
+
 TESTS = {
     "odd": test_odd,
     "even": test_even,
@@ -238,6 +250,7 @@ TESTS = {
     "sameas": test_sameas,
     "escaped": test_escaped,
     "in": test_in,
+    "between": test_between,
     "==": operator.eq,
     "eq": operator.eq,
     "equalto": operator.eq,
diff --git a/tests/test_async_filters.py b/tests/test_async_filters.py
index e9892f1..5e5836a 100644
--- a/tests/test_async_filters.py
+++ b/tests/test_async_filters.py
@@ -240,6 +240,24 @@ def test_sum(env_async, items):
     assert tmpl.render(items=items) == "21"
 
 
+@mark_dualiter("items", lambda: [4, 1, 3, 2])
+def test_median(env_async, items):
+    tmpl = env_async.from_string("{{ items()|median }}")
+    assert tmpl.render(items=items) == "2.5"
+
+
+@mark_dualiter("items", lambda: [{"value": 23}, {"value": 1}, {"value": 18}])
+def test_median_attribute(env_async, items):
+    tmpl = env_async.from_string("{{ items()|median('value') }}")
+    assert tmpl.render(items=items) == "18"
+
+
+@mark_dualiter("items", lambda: [])
+def test_median_empty(env_async, items):
+    tmpl = env_async.from_string("{{ items()|median(default='none') }}")
+    assert tmpl.render(items=items) == "none"
+
+
 @mark_dualiter("items", lambda: [{"value": 23}, {"value": 1}, {"value": 18}])
 def test_sum_attributes(env_async, items):
     tmpl = env_async.from_string("""{{ items()|sum('value') }}""")
diff --git a/tests/test_filters.py b/tests/test_filters.py
index 2cb53ac..441396f 100644
--- a/tests/test_filters.py
+++ b/tests/test_filters.py
@@ -444,6 +444,20 @@ class TestFilter:
         tmpl = env.from_string("""{{ values.items()|sum('1') }}""")
         assert tmpl.render(values={"foo": 23, "bar": 1, "baz": 18}) == "42"
 
+    def test_median(self, env):
+        tmpl = env.from_string("{{ values|median }}")
+        assert tmpl.render(values=[3, 1, 2]) == "2"
+        assert tmpl.render(values=[4, 1, 3, 2]) == "2.5"
+        assert tmpl.render(values=(x for x in [5, 1, 9, 7])) == "6.0"
+
+    def test_median_attribute(self, env):
+        tmpl = env.from_string("{{ values|median('v') }}")
+        assert tmpl.render(values=[{"v": 5}, {"v": 1}, {"v": 3}]) == "3"
+
+    def test_median_empty(self, env):
+        tmpl = env.from_string("{{ values|median(default=0) }}|{{ values|median }}")
+        assert tmpl.render(values=[]) == "0|None"
+
     def test_abs(self, env):
         tmpl = env.from_string("""{{ -1|abs }}|{{ 1|abs }}""")
         assert tmpl.render() == "1|1", tmpl.render()
diff --git a/tests/test_tests.py b/tests/test_tests.py
index 75178d6..3703a14 100644
--- a/tests/test_tests.py
+++ b/tests/test_tests.py
@@ -195,6 +195,14 @@ class TestTestsCase:
             ("stage", "(dev|stage)"),
         ]
 
+    def test_between(self, env):
+        tmpl = env.from_string(
+            "{{ 1 is between(1, 5) }}|{{ 5 is between(1, 5) }}|"
+            "{{ 3 is between(1, 5) }}|{{ 0 is between(1, 5) }}|"
+            "{{ 6 is between(1, 5) }}"
+        )
+        assert tmpl.render() == "True|True|True|False|False"
+
     def test_in(self, env):
         tmpl = env.from_string(
             '{{ "o" is in "foo" }}|'
```

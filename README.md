# req-trace

Checks which requirements are covered by unit tests that pass, and writes the
result as an Excel traceability matrix and a Word test report.

It reads requirements from Markdown and test results from JUnit XML, so it
works with any test runner that can write that format. I use it in
[adsb-pfd](https://github.com/Lamoara/adsb-pfd), a cockpit display in
JavaScript, and on itself.

> **En español:** herramienta de consola que cruza los requisitos con los
> resultados de los tests unitarios, avisa de los que no están probados y genera
> la matriz de trazabilidad en Excel y el informe de pruebas en Word.

## Install

Python 3.11 or later.

```bash
pip install git+https://github.com/Lamoara/req-trace
```

## Use

Write each requirement under a heading that starts with its identifier:

```markdown
### PFD-ALR-003 Bank angle
Bank above 35 degrees to either side shall raise a caution.
Verification: test
```

Name the requirement in the test:

```js
test('[PFD-ALR-003] bank angle alerts above 35', () => { ... });
```

With pytest, a `requirement` property does the same. This fixture turns it
into a marker, `@pytest.mark.req("PFD-ALR-003")`:

```python
@pytest.fixture(autouse=True)
def _link_requirements(request, record_property):
    for mark in request.node.iter_markers("req"):
        for id in mark.args:
            record_property("requirement", id)
```

Then compare both:

```console
$ req-trace docs/requirements.md results.xml --xlsx matrix.xlsx --docx report.docx
28 requirements: 25 passed, 1 not tested, 2 manual
96% of the testable ones pass
  PFD-ALR-003 not tested: Bank angle
```

The exit code is 0 if everything is covered, 1 if there are open points and 2
if a file cannot be read, so a CI job can stop on it.

| Status | Meaning |
|---|---|
| Passed | It has tests and all of them pass |
| Failed | At least one of its tests fails |
| Not run | At least one of its tests was skipped |
| Not tested | It should have a test and has none |
| Manual | It is verified by inspection, analysis or demonstration |

## Development

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e '.[dev]'
pytest --junitxml=results.xml
req-trace docs/requirements.md results.xml
```

Each change has an issue, a branch and a pull request. `main` always passes
the tests, and versions are tagged (`v0.1.0`, `v1.0.0`).

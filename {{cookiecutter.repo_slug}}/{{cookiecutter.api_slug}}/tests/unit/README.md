# Unit tests

One file per `app/` module, named `test_<module>.py`. All external I/O is mocked — a unit test
never reaches a queue, a database, or an LLM.

`test_scaffolding.py` ships with the template as a smoke check. Delete it once real tests cover
the same ground.

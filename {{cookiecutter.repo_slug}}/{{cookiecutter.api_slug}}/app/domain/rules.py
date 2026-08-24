# Modified by: {{ cookiecutter.author_name }}
"""Deterministic domain rules — plain code, zero LLM dependency, callable in a unit test.

This layer never imports app.infra.llm. Sequencing deterministic work into an LLM call is the
worker layer's job, not this one's. Put candidate generation, scoring, conflict rules, and any
cap applied to a model's own confidence here.
"""

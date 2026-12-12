"""The changeset context: obtaining a pull request's changes and deciding what to review.

Everything here is deterministic. It reads a diff and applies fixed rules
(fetching, parsing, exclusion), with no LLM call. Later stages (triage, overview,
review) consume its output and live in their own contexts.
"""

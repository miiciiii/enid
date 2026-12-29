# Engineering Principles

Standing engineering principles. They are a toolbox, not a checklist: no change has to satisfy every one. Apply a principle only where it makes sense for that code, and be able to say what concrete problem applying it prevents.

1. **KISS** - simplest correct solution, no premature generalization.
2. **YAGNI** - don't build for requirements that don't exist yet.
3. **DRY** - extract shared code only when duplication is the same underlying concept.
4. **WET** (counterpoint to DRY) - duplication is fine before a real pattern emerges; don't abstract on the 1st/2nd occurrence.
5. **SOLID** - Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, Dependency Inversion; design pressure, not dogma.
6. **Occam's Razor** - simplest design/explanation that fits actual requirements.
7. **POLA** (Principle of Least Astonishment) - code should behave as a reasonable dev/user expects.
8. **SoC** (Separation of Concerns) - distinct responsibilities in distinct places.
9. **Fail Fast** - surface errors early, near the source.
10. **Defensive Programming** - guard at trust boundaries (user input, external APIs); don't over-guard internal code already guaranteed by the framework.
11. **Rule of Three** - don't abstract until the same pattern appears a 3rd time.
12. **Make It Work, Make It Right, Make It Fast** - in that order, only as far as needed.
13. **LoD** (Law of Demeter) - talk to immediate collaborators, don't reach through chains of objects; not a concern for plain data or fluent/builder APIs.

The list is not closed.

- **When writing:** apply before a plan or non-trivial edit. When two principles conflict (e.g. DRY vs WET), prefer the simpler option absent a concrete current reason not to.
- **When reviewing:** a violation counts only if it names the principle, shows where, and states the concrete problem it causes. Style preference does not count.
- A repo's own stated rules take precedence.

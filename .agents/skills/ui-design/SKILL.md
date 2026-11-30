---
name: ui-design
description: Use when implementing or reviewing SeeHow frontend work, including React components, CSS, branding, keyboard interactions, and desktop UI tests.
---

# SeeHow frontend

Use [SeeHow’s component and styling choices](../../../docs/architecture/adr/ADR-011-design-system.md#component-and-styling-choice) for product-specific guidance and Ant Design for defaults.

- Use the [canonical SeeHow mark](../../../docs/design/seehow.svg) for the logo, favicon, and desktop icon.
- For layout, spacing, typography, color, or component appearance, read the relevant section of the [Ant Design visual guide](../../../docs/design/design.md).
- When working with an Ant Design component, search for its name in the [component API and examples](../../../docs/design/llms-full.txt). For styling a specific part, look up the same component in the [semantic reference](../../../docs/design/llms-semantic.md).
- For behavior and keyboard interactions, consult the affected component and its tests. Use the [desktop verification steps](../../../README.md#run-the-tests) for changes that need the native window.

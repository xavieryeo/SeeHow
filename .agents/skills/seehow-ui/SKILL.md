---
name: seehow-ui
description: Use when implementing or reviewing SeeHow frontend work, including React components, CSS, branding, keyboard interactions, and desktop UI tests.
---

# SeeHow frontend

Use the SeeHow guidance in `docs/design/` for the part of the UI you are changing. Where SeeHow defines a product-specific rule, it takes precedence over the Ant Design defaults.

- For the SeeHow mark, favicon, or desktop icon, follow the [product logo guide](../../../docs/design/product-logo.md).
- For layout, spacing, typography, color, or component appearance, read the relevant section of the [Ant Design visual guide](../../../docs/design/ant-design/design.md).
- When working with an Ant Design component, search for its name in the [component API and examples](../../../docs/design/ant-design/llms-full.txt). For styling a specific part, look up the same component in the [semantic reference](../../../docs/design/ant-design/llms-semantic.md).
- For behavior and keyboard interactions, consult the affected component and its tests. Use the [desktop verification steps](../../../README.md#run-the-tests) for changes that need the native window.

---
name: astrablox-responsive-crossplatform-ui
description: Design and build responsive Roblox ScreenGuis across PC, Mobile, and Console: safe areas, UIListLayout/UIGridLayout/UIAspectRatioConstraint, spring button hover/press motion, toasts, HUDs, shops, and inventories.
---

# AAA Cross-Platform Roblox UI & Motion Juice

> Built-in **AstraBlox Ultimate Roblox Skill** — automatically routed by AstraBlox AI and pinnable via `@astrablox-responsive-crossplatform-ui`.

## When to Use
Use this skill whenever the user asks about: **ui, gui, hud, menu, shop ui, inventory ui, button, health bar, screen, mobile ui, dialog, toast**.

## Production Engineering Rules
- Use Scale (`UDim2.fromScale`) for responsive layout sizing paired with `UIAspectRatioConstraint`, `UISizeConstraint`, `UIPadding`, `UIListLayout`, and `UIGridLayout` — NEVER hardcode pixel positions that clip off 390px phone screens.
- Respect `ScreenGui.ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets` (or `TopbarSafeInsets`) so HUD elements never collide with Roblox's topbar, chat, or mobile thumbstick/jump buttons.
- Add tactile motion polish via `TweenService` (Cubic/Back Out): subtle hover scale (`1.04x`), press squish (`0.95x`), smooth modal fade/slide transitions, UI click/confirm/error SFX, and auto-dismissing stacked toast notifications.
- Maintain strong visual hierarchy: crisp dark glass or vibrant stylized cards, `UIStroke` borders, `UIGradient` depth, `TextScaled` with `UITextSizeConstraint` for readability across resolutions.
- Support keyboard shortcuts, touch taps, and gamepad `Selectable`/`GuiService.SelectedObject` navigation automatically.

## Standard Execution Workflow
1. Define a centralized `UITheme` token module (colors, corner radii, fonts, spring durations).
2. Build clean ScreenGui hierarchy under `StarterGui` or construct via client UI module with reusable component builders.
3. Wire interactive hover/press feedback, live state bindings, and verify PC 16:9 + Mobile portrait/landscape safe areas.

## Quality Gate Before Finishing
- Zero deprecated Roblox APIs (`wait`, `spawn`, `delay`, `BodyVelocity`, `Humanoid:LoadAnimation`, legacy `Chat`).
- Clean `--!strict` Luau with server authority on all gameplay, economy, and combat state.
- Proper Roblox stud scale, grounded pivots, clean Explorer organization, and 60 FPS mobile readiness.

---

© 2026 AstraBlox. Part of the [AstraBlox plugins](https://github.com/ygs22vbqbp-sudo/astrablox-plugins); free to use for building your own games under the LICENSE, not to republish. AstraBlox™ is a trademark of AstraBlox.

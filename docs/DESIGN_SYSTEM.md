# ShadeX design system for ShadeForge

The ShadeX portfolio Developer view uses strong brand typography, profile-led navigation and sections for projects and engineering work. Carry over the typography hierarchy and ShadeX identity while keeping the workspace compact. The following tokens are proposed for the product interface. Target a subdued dark developer workspace with an optional light theme. The primary layout has a workspace rail, navigation panel, editor, AI panel and collapsible bottom drawer. Narrow screens switch secondary panels to drawers. Persist layouts per workspace and provide a reset action.

| Token | Dark | Light |
| --- | --- | --- |
| Canvas | #101217 | #F5F7FA |
| Surface | #181D25 | #FFFFFF |
| Text | #E8EBF2 | #172033 |
| Muted text | #A7B2C5 | #485467 |
| Focus | #78B7FF | #174FA5 |

Use system sans for controls and monospace for code. Space components on a 4 px grid. Use color plus signs and text for diff additions, deletions and permission status. Keep motion optional and respect reduced-motion settings. Every action has a keyboard path and visible focus. Restore focus after dialogs. Announce terminal, streaming and task updates without overwhelming assistive technology.

Approval dialogs show action, target, data and destination, relevant diff or command, and a clear deny action. Failed actions retain context and show actionable error text. Dashboard views surface actual status and have loading, empty and error states. Validate keyboard navigation and WCAG AA contrast when components ship.

Reference inspected read-only in the Developer view of the [ShadeX portfolio](https://www.chetanbiranje.tech/).

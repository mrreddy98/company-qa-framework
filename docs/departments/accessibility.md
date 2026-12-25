# Accessibility and usability

**Mission:** make sure people can use the app with a keyboard, a screen reader, large text or one hand.

**Owns:** `accessibility`, at WCAG 2.2 level AA.

## What to check

| App | Focus |
| :--- | :--- |
| Web | Keyboard only, visible focus, labels, contrast, 200% zoom |
| PWA | As web, inside the installed window; update and offline messages are announced |
| Mobile | VoiceOver and TalkBack, largest system font, touch target size, reduced motion |
| API | Clear error messages with the field name, so the UI can show them properly |

Use the [WCAG 2.2 AA checklist](../../manual_qa/accessibility_manual_checklist.md). Automated scans: [accessibility guide](../../non_functional/accessibility/README.md).

WCAG 2.2 added nine criteria and dropped 4.1.1 Parsing. If a tool or audit still reports 4.1.1, it follows an older version. Source: [W3C, What's New in WCAG 2.2](https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/).

## Ten-minute check for any screen

1. Unplug the mouse. Finish the main task with Tab, Enter, Space, arrows and Esc.
2. Watch the focus ring. You must always see where you are.
3. Zoom to 200%. Nothing overlaps or disappears.
4. Turn on the screen reader and submit an empty form. You must hear what went wrong.

## What a senior sees that juniors miss

- **A scan with no errors is the start.** A tool sees that a label exists. It cannot see that the label is wrong.
- **Focus after change.** When a dialog closes or an item is deleted, where does focus go?
- **ARIA can make it worse.** Use a real `<button>` before a `div` with a role.
- **Errors shown only in red** are invisible to some users.
- **Fix the shared component.** One repaired date picker fixes twenty screens.

## In and out

| Inputs | Outputs |
| :--- | :--- |
| Designs with focus and error states, component library, key journeys | Scan report, completed checklist, bugs with the WCAG criterion number |

## Exit criteria

- [ ] No critical or serious scan result left without a waiver.
- [ ] Every key journey finished by keyboard and with one screen reader.
- [ ] Checklist complete for changed screens.

## Handoffs

- To design: contrast and focus problems, before build.
- To [automation](automation.md): scans for each fixed page. Tests that locate by role and label help both sides.
- To [release](release.md): the signed checklist.

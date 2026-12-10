# Live regions, loading and accessibility

Sources:
- MDN ARIA live regions: https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/ARIA_Live_Regions
- MDN `status` role: https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Roles/status_role
- MDN `alert` role: https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Roles/alert_role
- MDN `progressbar` role: https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Roles/progressbar_role
- WCAG 2.2 quick reference: https://www.w3.org/WAI/WCAG22/quickref/

## Facts (MDN)
- `aria-live="polite"` announces changes when the user is idle; `assertive` interrupts, so use it
  sparingly.
- `role="status"` is an implicit polite live region (for advisory info, e.g. "Loading NLTK… 60%").
- `role="alert"` is assertive (for errors only).
- **Put live regions in the initial HTML.** Regions added dynamically may not be announced. Change
  their text content to announce.
- `role="progressbar"` with `aria-valuenow/min/max`, or a native `<progress>` element.

## Project UX rules
- Privacy line right above the textarea: **"Your résumé is analysed in your browser. It is never
  uploaded."** It must be true (privacy-reviewer verifies).
- The first visit downloads several MB: say so ("First load downloads the analysis engine, about X MB;
  later visits are faster").
- Label the textarea (`<label for>`). Keyboard-operable everything; visible focus.
- Results: headings "Skills you have" and "Skills to add", each a list. Don't encode have/missing with
  color alone: add icons or text.
- Contrast: at least 4.5:1 for text (WCAG 1.4.3).
- Provide a "Try a sample résumé" button so graders can demo it instantly.

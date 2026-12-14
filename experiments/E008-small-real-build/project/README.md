# Tool library

A neighbourhood lends out tools. Members borrow from the shed on Saturdays. Volunteers run the desk and use these pages.

Run it with `npm start` (port 3000, or `PORT`) and test it with `npm test`. There are no packages to install, and we want it to stay that way.

## How the code is laid out

| Where | What |
| --- | --- |
| `src/server.mjs` | `handle(url)` turns an address into `{ status, html }`; below it, the small server around it |
| `src/pages/` | One file per page. A page is a function from the store and the address to HTML |
| `src/store.mjs` | Reads the three files in `data/` and answers questions about them |
| `src/dates.mjs` | Dates are plain text, `2026-05-09`. Never build a `Date` outside this file |
| `src/html.mjs` | `page()`, `table()` and `esc()`. Everything that came from a person goes through `esc()` |

## Things we learned the hard way

- Every page takes `?today=2026-05-09`, so that the desk can look at another day and the tests do not depend on the calendar.
- `data/loans.json` was typed in by several people. A loan that came back has a `returned` date; one that is out has `null` or no `returned` at all.
- Some tools were lent as a set, so a loan has a list of tool numbers, not one.
- Phone numbers are for the desk's paper list. They never go on a page.
- Names are not unique. We have two people called Ana Pires. Always go by the member's number.

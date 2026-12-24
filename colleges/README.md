# Adding a new college

1. Copy the `demo` folder and rename it: small letters, no spaces (example: `abc-college`).
2. In its `college.json`, change the college's name, principal, dates and Google link (`attendanceApi`).
3. In its `icons` folder, replace `logo.png` with the college's logo. Add `principal.jpg` (optional).
4. Run `python3 tools/make-icons.py abc-college`, then `node tools/build.mjs`.

The finished app is in `dist/abc-college/`. The build stops if a college uses another college's Google link,
or if a name from the master college is left in its app.

Never put student data, PINs or passwords in this folder: it is published on the internet.

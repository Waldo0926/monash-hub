# Monash Hub browser extension

Shows a student's own classes, assignments and marks on [/school](https://monashhub.secureview.tech/school). A website cannot read another website, so this extension does the reading in the student's own browser.

## What happens

1. The student presses Sign in on `/school`. The first time, `consent.html` says what will be read and where it stays, and nothing is read before the student agrees.
2. The school's own page opens in that tab.
3. The student signs in there. The password goes to the school only.
4. Once the page behind the sign-in has loaded, a reader takes the fields below, the tab closes, and the Monash Hub tab comes back.

| Site | Page | What is read |
| --- | --- | --- |
| Allocate+ | the pages for this year and, from October to March, the year next to it | units, allocated classes with room and teacher, groups not allocated yet |
| Moodle | assignment list and grade report of running units | assignments, due dates, whether handed in, marks |
| WES | results page | marks, grades, WAM and GPA |
| Attendance (Malaysia), optional | class list and attendance rates | classes with and without a code, the school's rate per unit and semester |
| OnTrack, optional | the project list the page itself loads | tasks, dates and status |

The last two came with 1.3.0. Not everyone uses them, so they are in `optional_host_permissions`: the browser asks for each site when the student presses Sign in for it, and an update does not switch the extension off for the others. Their readers are registered with `chrome.scripting` after that yes. The page where a code is typed is never opened, and OnTrack comments are not read because that marks them as read.

Allocate+ is [two sites that take turns by year](https://www.monash.edu/students/admin/timetables/allocate/login). Classes of the October and November intakes and of Summer semester A stay on the old year's site until February, so around New Year the same tab opens one site after the other. The site for 2026 is an older version: `allocate-old.js` reads it, with `allocate-page.js` inside the page because the timetable is in a variable there. Both can go once 2026 is no longer read, after March 2027.

## Limits kept on purpose

- Read only. It does not submit, look for codes, check in, pick classes or change an enrolment. The WES enrolment form is not in the manifest.
- A school page is read only after a press on `/school`, only in the tab that press opened, and only for 20 minutes.
- The data stays in `chrome.storage.local` of the student's browser. The extension sends nothing to Monash Hub's server or anywhere else. "Clear it all" on `/school` deletes it.
- Only `https://monashhub.secureview.tech` can ask for the data.
- The permissions are `storage` and `scripting`. The second one only adds the two optional readers.

## Try it

Open `chrome://extensions`, turn on Developer mode, choose Load unpacked and pick this folder. Then open `/school`.

`e2e/tests/school.spec.ts` loads the extension in Chromium against made-up school pages.

## Publish

The name must not look like the university's own. `my.monash` is the official portal, so the store name is 马莫百科学习同步 and says it is unofficial.

1. Raise `version` in `manifest.json`.
2. From the repository root run `git archive --format=zip -o school-extension.zip HEAD:extension` and upload the file to the Chrome Web Store and Edge Add-ons.
3. After it is listed, put its address in `frontend/data/schoolExtension.ts`. Until then `/school` says the extension is not in the store yet.

The readers do the same job as the ones in the 马莫百科 app. When the school changes a page, fix both.

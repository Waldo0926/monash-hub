# Monash Hub browser extension

Shows a student's own classes, assignments and marks on [/school](https://monashhub.secureview.tech/school). A website cannot read another website, so this extension does the reading in the student's own browser.

## What happens

1. The student presses Sign in on `/school`. The first time, `consent.html` says what will be read and where it stays, and nothing is read before the student agrees.
2. The school's own page opens in that tab.
3. The student signs in there. The password goes to the school only.
4. Once the page behind the sign-in has loaded, a reader takes the fields below, the tab closes, and the Monash Hub tab comes back.

| Site | Page | What is read |
| --- | --- | --- |
| Allocate+ | dashboard | units, allocated classes with room and teacher, groups not allocated yet |
| Moodle | assignment list and grade report of running units | assignments, due dates, whether handed in, marks |
| WES | results page | marks, grades, WAM and GPA |

## Limits kept on purpose

- Read only. It does not submit, check in, pick classes or change an enrolment. The WES enrolment form is not in the manifest.
- A school page is read only after a press on `/school`, only in the tab that press opened, and only for 20 minutes.
- The data stays in `chrome.storage.local` of the student's browser. The extension sends nothing to Monash Hub's server or anywhere else. "Clear it all" on `/school` deletes it.
- Only `https://monashhub.secureview.tech` can ask for the data.
- The only permission is `storage`.

## Try it

Open `chrome://extensions`, turn on Developer mode, choose Load unpacked and pick this folder. Then open `/school`.

`e2e/tests/school.spec.ts` loads the extension in Chromium against made-up school pages.

## Publish

The name must not look like the university's own. `my.monash` is the official portal, so the store name is 马莫百科学习同步 and says it is unofficial.

1. Raise `version` in `manifest.json`.
2. From the repository root run `git archive --format=zip -o school-extension.zip HEAD:extension` and upload the file to the Chrome Web Store and Edge Add-ons.
3. After it is listed, put its address in `frontend/data/schoolExtension.ts`. Until then `/school` says the extension is not in the store yet.

The readers do the same job as the ones in the 马莫百科 app. When the school changes a page, fix both.

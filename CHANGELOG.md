# Change Log

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog] and this project adheres to [Semantic Versioning].

<!--
GitHub MD Syntax:
https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax

Highlighting:
https://docs.github.com/assets/cb-41128/mw-1440/images/help/writing/alerts-rendered.webp

> [!NOTE]
>
> Highlights information that users should take into account, even when skimming.

> [!TIP]
>
> Optional information to help a user be more successful.

> [!IMPORTANT]
>
> Crucial information necessary for users to succeed.

> [!WARNING]
>
> Urgent info that needs immediate user attention to avoid problems.

> [!CAUTION]
>
> Advised about risks or negative outcomes of certain actions.
-->

## [In Development] - Unreleased

<!--
Section Order:

### Added
### Fixed
### Changed
### Deprecated
### Removed
### Security
### Miscellaneous
-->

<!-- Your changes go here -->

### Fixed

- Update total and pending SRP cost in the dashboard when changing the payout amount
  of a request
- Bulk actions not being displayed after table redraw when filtering the table (#649)

### Changed

- Use AA template tag for Django SRI compatibility

## [5.14.2] - 2026-12-09

### Fixed

- Bonus group percentage being recalculated when accepting/rejecting SRP requests,
  which could lead to wrong bonus percentage being displayed after such an action

## [5.14.1] - 2026-12-09

### Changed

- Switched server-side DataTables to POST to prevent URLs from potentially getting
  too long for GET requests, which could lead to HTTP 414 errors when filtering

## [5.14.0] - 2026-12-07

### Removed

- Support for Python 3.11

## [5.13.0] - 2026-11-29

### Added

- Internal debrief link (optional) to SRP links, which can be used to link to a
  debrief discussion for the fleet, so that the SRP team can get more information
  (e.g., potential fitting changes) that might be relevant for their decision on
  whether to approve or deny the SRP request
- Access to SRP link edit for FCs; FCs can now edit their own SRP links, but not those
  of other FCs, to update the links to the AAR/BR and internal debrief

## [5.12.0] - 2026-11-26

### Added

- Templates for all visible columns in our server-side DataTables
- Bonus SRP group support, which allows to set a bonus payout percentage for certain
  groups

### Changed

- Bump `django-eveonline-sde` dependency to >=2.0.0

## [5.11.1] - 2026-11-18

### Fixed

- `fittings` was wrongly treated as mandatory module, it's optional again now (#614)

## [5.11.0] - 2026-11-18

### Added

- Doctrines as autosuggest in the "Create SRP Link" form, when the `fittings` app is
  installed and doctrines are configured
- Change the SRP link for an existing SRP request in the SRP link view, in case the
  wrong link was selected when creating the request (#451)

### Changed

- Use the `get_sentinel_user` function from the Alliance Auth API, instead of
  reinventing the wheel with our own
- The "Requests" column in the dashboard tables is now orderable, so that you can sort
  the SRP links by the number of pending requests

### Fixed

- `format_lazy` for translations to apply properly in the SRP request form

## [5.10.0] - 2026-11-15

### Added

- ESI killmail link support for killmails that are not yet on zKillboard, meaning,
  pilots can now also post the "external link" from their in-game kill reports to
  request SRP for their losses, instead of having to wait for zKillboard to process the
  killmail first \
  ![Copy External Kill Link](docs/images/changelog/copy-external-kill-link.png "Copy External Kill Link")

### Fixed

- Killmail ID should be read-only in admin

### Changed

- The error message when the killmail is not found in zKillboard's API response has
  been changed to let the user know to try again in an hour or two

### Removed

- Mandatory field marker from the "Additional Information" field in the SRP request
  form, as it is optional and not mandatory

## [5.9.0] - 2026-11-11

### Added

- Clarification in the "SRP requests" view on the "Additional Information" column
  that only an excerpt of the additional information is shown, and that the full text
  can be seen in the request detail modal

### Fixed

- Bootstrap tooltips in "View SRP requests" table restored

### Changed

- Moved "ISK lost" and "SRP payout" to templates for the "My SRP requests" view
  DataTable
- SRP link DataTables are now server-side processed
- Reformatted fleet time in the "View SRP requests" overview header to match the rest
  of the app's date and time formatting

## [5.8.0] - 2026-11-09

### Added

- "Pending cost" field to the overview section in the SRP link view, which shows the
  potential cost of all pending SRP requests for that link

### Fixed

- AttributeError: 'NoneType' object has no attribute 'character_name'

### Removed

- Unnecessary helper functions in favor of Alliance Auth framework functions
- Unused database field

## [5.7.1] - 2026-11-07

### Fixed

- `display` function in the editable payout field

## [5.7.0] - 2026-11-07

### Added

- `total_cost` property to the `SrpLink` model, which calculates the total cost of all
  SRP requests for that link to improve performance when displaying the total cost in
  the Dashboard view
- DataTable column indices for easier reference

### Fixed

- Date format in the Dashboard tables
- Put a permission lock on the "show_all_links" Ajax request, so that only users with
  the `aasrp.manage_srp` permission can see all SRP links when opening the Ajax link
  directly

### Changed

- Move helper functions into "global" JS
- Aggregate the total cost of all SRP links instead of running through all SRP requests
  to calculate the total cost, which should improve performance for instances with a
  lot of SRP links and requests

## [5.6.1] - 2026-11-06

### Fixed

- Valid URLs are now enforced for killmails and AAR links
- Displayed text for AAR links in the Dashboard SRP links table
- Uncaught ReferenceError: `_bootstrapTooltip` is not defined
- Some table columns that shouldn't be orderable are now not orderable anymore

## [5.6.0] - 2026-11-06

### Added

- Global setting to select who receives the SRP payout, the main character or the
  character that lost the ship. This setting affects which in-game character info
  window will be opened when clicking the "Open in-game" button in the SRP requests
  table
- Global setting to select how the payout amount is edited, either as popup as it
  has been the case so far (default), or inline in the table column

### Fixed

- Dashboard card header
- Dashboard SRP link filter permissions

### Changed

- Dashboard DataTables are now server-side processed, which should improve performance
  for users with a lot of SRP links and requests

## [5.5.0] - 2026-11-04

### Added

- Additional Information column to the SRP requests table (Thanks @pvyParts)
- When entering a payout value in the SRP requests table, hitting `Return` now not
  only saves the value, but also jumps to the next eligible value field, to match
  the behaviour of the built-in SRP module (Thanks @pvyParts)
- Simple filter for the SRP links table in the Dashboard view, to show only links
  with pending requests

### Changed

- Request code is now hidden in the View SRP requests table, as it serves no real
  purpose there (Throwing the request code in the search field still will result in
  the SRP request you are looking for)
- Column sizes in the View SRP requests table have been adjusted

## [5.4.0] - 2026-11-03

### Added

- A button for SRP managers to open a character's info in-game and copy the ISK amount to
  clipboard for much less of a clickfest during payouts (Thanks @pvyParts)

> [!NOTE]
>
> There is an ESI issue with this endpoint where you will want to open an info
> box before the ESI call will work.
>
> [See this ESI issue for details](https://github.com/esi/esi-issues/issues/1349#issuecomment-1557991662)…

### Fixed

- Unhandled upstream failures potentially cause HTTP 500 on SRP submission (Thanks @ev0ldave)
- SRP request save is not atomic and allows duplicate requests for the same killmail (Thanks @ev0ldave)
- Translations updated

## [5.3.0] - 2026-10-04

> [!IMPORTANT]
>
> **This version needs Alliance Auth v5.5.0 or newer!**
>
> Please make sure to update your Alliance Auth instance **before** you install this
> version; otherwise, an update to Alliance Auth will be pulled in unsupervised.

### Changed

- Switch to `httpx2`

## [5.2.1] - 2026-09-08

### Fixed

- URL parameter for dropdown filters in "My SRP Requests" view
- Ajax URL name for server-side DataTable in "My SRP Requests" view

### Changed

- Error handling improved when fetching killmail information from zKillboard's API
- Translations updated

### Removed

- Unnecessary template inclusions

## [5.2.0] - 2026-08-04

### Changed

- Use `pk` instead of `id` when referring to the primary key of a model instance, since `id` is not guaranteed to be the primary key in Django.
- CSS modernized (If you have an older browser that can't handle the new CSS, update your browser…)

## [5.1.0] - 2026-07-09

> [!IMPORTANT]
>
> **This version needs Alliance Auth v5.2.0 or newer!**
>
> Please make sure to update your Alliance Auth instance **before** you install this
> version; otherwise, an update to Alliance Auth will be pulled in unsupervised.

### Changed

- Migrated to Alliance Auth proxy models for `Permission`, `User` and `Group`

## [5.0.1] - 2026-07-07

### Added

- Support for Python 3.14

### Changed

- Migration dependency updates to squashed migrations in Alliance Auth v5
- Translations updated

## [5.0.0] - 2026-06-07

> [!IMPORTANT]
>
> **This version needs Alliance Auth v5!**
>
> Please make sure to update your Alliance Auth instance **before** you install this
> version, otherwise an update to Alliance Auth will be pulled in unsupervised.

> [!WARNING]
>
> If you haven't updated to AA SRP v4 yet, please make sure to read the
> update instructions (v4.0.0 and v4.1.0) and update to at least v4.1.0 before
> updating to this version, otherwise, the app will not work properly.

### Removed

- Support for Alliance Auth v4
- Deprecated migrations

## [4.4.0] - 2026-06-02

### Fixed

- Grammar - No space before ellipsis

### Changed

- Modular providers
- Translations updated

## [4.3.0] - 2026-05-06

### Fixed

- CSS classes in DataTables dropdown filter in "My SRP Requests" view
- Take duplicate items in SDE into account

### Changed

- Shorten DataTables options in DataTables initialization
- Translations updated

### Miscellaneous

- Ready for Alliance Auth v5

## [4.2.3] - 2026-04-08

### Fixed

- Restored missing "Additional Information" to SRP team Discord message

### Changed

- Sanitize user input to prevent potential XSS vulnerabilities
- Ajax URLs shortened
- Replaced deprecated templatetag
- (Internal) Typehinting improved

## [4.2.2] - 2026-03-11

### Changed

- Move away from `django.utils.datetime_safe` in preparation for Alliance Auth v5
- Move generation of SRP link and request codes into the model save method
- (Internal) Better property names for the `SrpLink` model

## [4.2.1] - 2026-03-10

### Fixed

- Total SRP cost displayed in SRP link view is now correctly localized

### Changed

- Admin views for SRP links and SRP requests to be read-only. SRP links and SRP requests should not be changed via the admin interface.

### Removed

- Unnecessary DataTables initialization

## [4.2.0] - 2026-03-08

### Added

- Dropdown filter for the "My SRP Requests" view to filter by request character, ship type, and request status

### Fixed

- Total SRP costs calculation in "My SRP Requests" view

## [4.1.0] - 2026-03-08

> [!IMPORTANT]
>
> This version includes a new dependency, so please make sure to read the update
> instructions carefully before updating to this version, otherwise, the app will
> not work properly.

### Changed

- Switched the DataTable in "My SRP Requests" view to server-side processing, which
  should improve performance for users with a lot of SRP requests.
- Switched to SDE (This will save a bunch of ESI calls)

### Update Instructions

After installing this version, modify your `INSTALLED_APPS` in your `local.py` (or
`conf/local.py` for Docker installations):

```python
INSTALLED_APPS += [
    # …
    "eve_sde",  # Only if not already added for another app
    "aasrp",  # This one should already be in there
    # …
]

# This line is right below the `INSTALLED_APPS` list, and only if not already added for another app
INSTALLED_APPS = ["modeltranslation"] + INSTALLED_APPS
```

Add the following new task to ensure the SDE data is kept up to date:

```python
if "eve_sde" in INSTALLED_APPS:
    # Run at 12:00 each day
    CELERYBEAT_SCHEDULE["EVE SDE :: Check for SDE Updates"] = {
        "task": "eve_sde.tasks.check_for_sde_updates",
        "schedule": crontab(minute="0", hour="12"),
    }

    # Set the following when you have a bare metal installation, or Docker with a
    # non-standard storage for `myauth`
    ESDE_TASK_SPLIT = True
```

Migrate and populate SDE:

```shell
python manage.py migrate eve_sde
python manage.py esde_load_sde
```

Migare the app and run static collection:

```shell
python manage.py migrate aasrp
python manage.py collectstatic --noinput
```

## [4.0.0] - 2026-02-24

> [!IMPORTANT]
>
> This release completes transitioning away from Django Eveuniverse as a dependency,
> which was already started in v3.0.0.
>
> Before you update to this version, please make sure to update to at least v3.0.0
> first and run the migrations, otherwise, you might run into issues with missing
> dependencies.

### Removed

- Dependency on Django Eveuniverse from the migrations. \
  Older migrations have been squashed, so there are no more migrations that require it.

## [3.3.1] - 2026-02-03

### Changed

- Translations updated

## [3.3.0] - 2026-01-23

> [!IMPORTANT]
>
> This version is utilising features that are only available in Alliance Auth >= 4.12.0.
> Please make sure to update your Alliance Auth instance before installing this version,
> otherwise, an update to Alliance Auth will be pulled in unsupervised.

### Changed

- Enabled global search in the DataTables
- Allow clicking on table headers to change the sorting order
- Switched to DataTables 2 provided by Alliance Auth, instead of bundling it ourselves
- Minimum requirements:
  - Alliance Auth >= 4.12.0

## [3.2.1] - 2026-01-05

### Changed

- Update pending SRP request number in the menu badge when actioning requests
- Translations updated

## [3.2.0] - 2025-12-02

### Fixed

- `z-index` for the "Bulk Actions" overlay in the "SRP Requests" view

### Changed

- Internal ESI handling improved to save a couple of calls to Django-ESI
- Translations updated

### Removed

- `allianceauth-app-utils` as dependency

## [3.1.2] - 2025-11-18

### Fixed

- Notification title should not be translated, as we don't know the language of the user

## [3.1.1] - 2025-11-18

### Fixed

- SRP requests no longer able to be filtered by Status ([#392](https://github.com/ppfeufer/aa-srp/issues/392))
- Column width in "My SRP requests" view

## [3.1.0] - 2025-11-15

### Changed

- Switched to DataTables 2
- ESI handling improved

## [3.0.0] - 2025-11-12

### Fixed

- Cursor CSS class in SRP tables
- Call original `initComplete` handler when reloading DataTables via Ajax

### Changed

- Switched to OpenAPI3 specification for ESI endpoints
  - Dependency to `django-esi` set to `>=8,<9`
  - Set compatibility date to 2025-11-06 (November 6th, 2025)
- Preparation to remove the dependency on `django-eveuniverse` in future versions
- A bit of refactoring
- Globally load Bootstrap tooltips in AA-SRP views
- Translations updated

## [3.0.0-beta.2] - 2025-11-04

> [!CAUTION]
>
> This is a BETA version, not intended for production use!
> Please test it in a safe environment first and [report any issues you find](https://github.com/ppfeufer/aa-srp/issues).
>
> This version is pulling in an BETA version of `django-esi` as well,
> so please be aware that this might break at any time.

### Fixed

- Cursor CSS class in SRP tables
- Call original `initComplete` handler when reloading DataTables via Ajax

### Changed

- Globally load Bootstrap tooltips in AA-SRP views

## [3.0.0-beta.1] - 2025-10-19

> [!CAUTION]
>
> This is a BETA version, not intended for production use!
> Please test it in a safe environment first and [report any issues you find](https://github.com/ppfeufer/aa-srp/issues).
>
> This version is pulling in an BETA version of `django-esi` as well,
> so please be aware that this might break at any time.

### Changed

- Switch to OpenAPI3-based ESI client
  - Set ESI compatibility date to 2025-09-30 (September 30, 2025)
- Preparation to remove the dependency on `django-eveuniverse` in future versions
- A bit of refactoring

## [2.13.2] - 2025-10-18

### Fixed

- Only killmails from zKillboard need a trailing slash

## [2.13.1] - 2025-10-07

### Changed

- JS settings merge simplified
- Translations updated

## [2.13.0] - 2025-09-22

### Changed

- Switch to JS number formatter provided by the Alliance Auth framework
- Minimum requirements
  - Alliance Auth >= 4.10.0

## [2.12.3] - 2025-09-15

### Added

- Docker install and update instructions
- Check for missing trailing slashes in killmail URLs and add them if necessary ([#348](https://github.com/ppfeufer/aa-srp/issues/348))

### Fixed

- Only render icon markup for top navigation buttons when there is an icon

### Changed

- Simplify Discord embed color mapping

### Removed

- Obsolete setting

## [2.12.2] - 2025-09-02

### Fixed

- DataTables `initComplete` actions
- Button types in forms

### Changed

- Bootstrap tooltip initialization simplified
- Switch to Terser for JavaScript compression

## [2.12.1] - 2025-08-17

### Fixed

- Form buttons not working

## [2.12.0] - 2025-08-14

### Changed

- Use AA framework JS functions
- Minimum requirements
  - Alliance Auth >= 4.9.0
- Translations updated

## [2.11.0] - 2025-08-05

### Added

- Bulk actions for approval and removal of SRP requests

### Changed

- Switch from XHR requests to Fetch API for own ajax calls
- Admin pages improved
- Translations updated

### Fixed

- SRP team Discord notification template to show additional information only when available

## [2.10.0] - 2025-07-08

### Added

- New dependency
  - `django-esi>=7.0.1`

### Changed

- User Agent generation updated to match latest `django-esi` guidelines

## [2.9.2] - 2025-06-22

### Fixed

- Exception when SRP Team Channel is unconfigured ([#314](https://github.com/ppfeufer/aa-srp/issues/314))

## [2.9.1] - 2025-06-19

### Fixed

- SRP fleet name in notifications ([#311](https://github.com/ppfeufer/aa-srp/issues/311))

## [2.9.0] - 2025-06-03

### Fixed

- Accidentally escaping apostrophes in character names in the SRP request notification

### Changed

- Translations updated

### Removed

- Cache breaker for static files. Doesn't work as expected with `django-sri`.

## [2.8.1] - 2025-05-05

### Changed

- Translations updated

## [2.8.0] - 2025-04-23

### Added

- Templates for notifications

### Changed

- Refactored notifications

## [2.7.3] - 2025-04-09

### Fixed

- Ensure string is properly translated

## [2.7.2] - 2025-04-09

### Added

- Copy to clipboard icon for SRP code in the SRP requests overview

### Fixed

- Don't try to translate Discord messages, it's not working

### Changed

- Request accepted/denied notification format unified
- Larger images in info modals
- Top navigation templates modularized
- Ajax calls logic refactored
- Managers refactored

### Removed

- Nav icons from desktop nav, as they should only be visible on mobile devices

## [2.7.1] - 2025-04-07

### Changed

- General code improvements
- Top navigations improved
- JavaScript rendering reduced, let Python do the heavy lifting
- Copy to Clipboard icon moved to Django template

## [2.7.0] - 2025-03-31

### Added

- Copy to clipboard buttons for request code and SRP payout ([#266](https://github.com/ppfeufer/aa-srp/issues/266))

### Changed

- Datatables render callbacks unified
- Use framework CSS classes (Bootstrap and AA Framework) instead of custom CSS

### Removed

- Unused code

## [2.6.1] - 2025-03-08

### Changed

- Improve JavaScript number formatting
- Templatetag code improved
- Rewrite user agent
- Improve Datatables localization
- Translations updated

## [2.6.0] - 2025-02-02

### Changed

- Use `django-sri` for sri hashes
- Minimum requirements
  - Alliance Auth >= 4.6.0

## [2.5.5] - 2025-01-13

### Fixed

- Escaping translation strings to fix potential issues with French and Italian translations

### Changed

- Set user agent according to MDN guidelines

## [2.5.4] - 2024-12-14

### Added

- Python 3.13 to the test matrix

### Changed

- Translations updated

## [2.5.3] - 2024-12-05

### Changed

- Discord Proxy settings are now also applied to DM messages, missed that one in the last release…

## [2.5.2] - 2024-12-05

### Added

- Proper JS settings override
- Optional settings for Discord Proxy. Comes in handy when used in a Docker environment. (#240)

### Changed

- Localized numeric values
- Some inline JS improvements

## [2.5.1] - 2024-11-11

### Changed

- Switch forms to `ModelForm` where possible

## [2.5.0] - 2024-09-19

### Changed

- Switch to `django-solo` to provide the singleton for the settings model, instead of the custom implementation

## [2.4.0] - 2024-09-16

### Added

- [EVE-KILL](https://eve-kill.com/) to the list of valid killboards for posting killmails in SRP requests

### Changed

- Dependencies updated
  - `allianceauth`>=4.3.1
- French translation improved
- German translation improved
- Korean translation improved
- Russian translation improved
- Lingua codes updated to match Alliance Auth v4.3.1

## [2.3.1] - 2024-08-11

### Added

- Prepared Czech translation for when Alliance Auth supports it

### Fixed

- Request form being sent multiple times when clicked multiple times

### Changed

- French translation updated
- German translation updated
- Japanese translation updated

## [2.3.0] - 2024-07-30

### Added

- Bootstrap tooltips

### Changed

- "View all/active" button now is only shown when in the SRP links view
- Chinese translation updated
- French translation updated
- Japanese translation updated
- Korean translation updated

## [2.2.0] - 2024-06-18

### Fixed

- SRP payout not editable in translated views

### Removed

- Support for Python 3.8 and Python 3.9

## [2.1.1] - 2024-06-15

### Fixed

- SRP request status now shows its translated value in the SRP request detail modal

### Changed

- German translation updated

## [2.1.0] - 2024-06-13

### Added

- Integrity hashes to CSS and JS files to prevent tampering

### Fixed

- Killmail detection from zKillboard's API response.\
  Under certain circumstances, the zKillboard API returns more than one killmail in
  the response, which caused an error in the SRP request form.
  This has been fixed now.

### Changed

- "View all" button now switches between "View all" and "View active" to make it
  more obvious what it does
- Better navigation item names
- Top navigation improved

## [2.0.2] - 2024-05-16

### Changed

- Translations updated

## [2.0.1] - 2024-05-09

### Fixed

- Use Bootstrap 5 CSS and JS for Datatables in the SRP request view

### Changed

- Re-add the tooltip to SRP payout value field in the SRP request view

## [2.0.0] - 2024-03-16

> [!NOTE]
>
> **This version needs at least Alliance Auth v4.0.0!**
>
> Please make sure to update your Alliance Auth instance **before**
> you install this version, otherwise, an update to Alliance Auth will
> be pulled in unsupervised.

### Added

- Compatibility to Alliance Auth v4
  - Bootstrap 5
  - Django 4.2
- Native lazy loading support for images

### Changed

- JS modernized
- CSS modernizes
- Templates changed to Bootstrap 5
- Translations improved
- General code cleanup and modernization

### Removed

- Compatibility to Alliance Auth v3

## [2.0.0-beta.2] - 2024-02-19

> [!NOTE]
>
> **This version needs at least Alliance Auth v4.0.0b1!**
>
> Please make sure to update your Alliance Auth instance **before**
> you install this version, otherwise, an update to Alliance Auth will
> be pulled in unsupervised.

### Fixed

- Project classifier in `pyproject.toml`

## [2.0.0-beta.1] - 2024-02-18

> [!NOTE]
>
> **This version needs at least Alliance Auth v4.0.0b1!**
>
> Please make sure to update your Alliance Auth instance **before**
> you install this version, otherwise, an update to Alliance Auth will
> be pulled in unsupervised.

### Added

- Compatibility to Alliance Auth v4
  - Bootstrap 5
  - Django 4.2
- Native lazy loading support for images

### Changed

- JS modernized
- CSS modernizes
- Templates changed to Bootstrap 5
- Translations improved
- General code cleanup and modernization

### Removed

- Compatibility to Alliance Auth v3

## [1.21.0] - 2023-12-20

> [!NOTE]
>
> **This is the last version compatible with Alliance Auth v3.**

### Added

- Setting for the loss value source [#153]

### Fixed

- Pluralisation in a template string

### Changed

- German translation updated

## [1.20.8] - 2023-09-26

### Fixed

- Capitalization for translatable strings

### Changed

- Use `clean_setting` function from `allianceauth-app-utils` instead of reinventing the
  wheel and have our own
- Translations updated
- Test suite updated

## [1.20.7] - 2023-09-14

### Fixed

- Exception: 'NoneType' object has no attribute 'character_name' when opening the
  Dashboard view, and in one of the displayed SRP links is a fleet commander who
  doesn't exist anymore.

## [1.20.6] - 2023-09-12

### Fixed

- Catch `AttributeError` exception on migration from the AA built-in SRP module
- Don't create SRP requests for non-existent users on migration from AA built-in SRP
  module

### Changed

- Spanish translation improved
- Korean translation improved

## [1.20.5] - 2023-09-04

### Changed

- Discord notification handling moved to its own module
- Message generation for the SRP Team message simplified
- Using `SITE_URL` from `local.py`

## [1.20.4] - 2023-09-02

### Changed

- Korean translation improved
- Spanish translation improved

## [1.20.3] - 2023-08-13

### Fixed

- Bootstrap CSS fix

## [1.20.2] - 2023-07-31

### Fixed

- TypeError: getattr() takes no keyword arguments
- TypeError: str.replace() takes no keyword arguments

### Changed

- Footer template to make it easier for translators

## [1.20.1] - 2023-07-30

### Added

- Footer to promote help with the app translation

### Changed

- Ukrainian translation improved
- Minor code refactoring

## [1.20.0] - 2023-06-24

**This release includes all the changes from
[v1.20.0-alpha.1](https://github.com/ppfeufer/aa-srp/blob/master/CHANGELOG.md#1200-alpha1---2023-06-21)
as well as the following:**

### ⚠️ Important ⚠️

#### Updating From the Alpha Version

If you by any chance installed
[v1.20.0-alpha.1](https://github.com/ppfeufer/aa-srp/blob/master/CHANGELOG.md#1200-alpha1---2023-06-21)
you have to reset the migrations **before** updating to this version. This release contains
multiple migrations from the development process that have been combined.

To reset the migration from the Alpha version, run:

```shell
python manage.py migrate aasrp 0009
```

If you are unsure, you can check which migrations are applied with:

```shell
python manage.py showmigrations aasrp
```

If the last line does **not** say `[X] 0010_change_model_names_and_verobose_names`,
you are good to go. (And yes, I know, there is a typo in that migration name.)

#### Updating Process

This version has quite some changes to its database models, so please make sure to
back up your database before you update.

These database changes mean that apps which use any of this app's DB tables (e.g.:
Grafana Dashboards if you use them or [AA Fleet Pings]) will break and will need to
be updated as well. For [AA Fleet Pings] there will be a release alongside this one.

Once you have your database backed up, run the following:

```shell
pip install aa-srp==1.20.0
python manage.py migrate aasrp
```

After that, update all other apps that need to be updated following the usual process.

### Removed

- Hardcoded category ID and using the constant from `django-eveuniverse` directly

### Changed

- Moved settings from `local.py` to the database
- Existing translations improved
- Minimum requirements
  - allianceauth>=3.0.0
  - allianceauth-app-utils>=1.19.0
  - django-eveuniverse>=1.2.0

### Fixed

- `AttributeError: 'NoneType' object has no attribute 'character_name'` for
  `SrpRequest` model
- SRP code in discord channel message

## [1.20.0-alpha.1] - 2023-06-21

### Changed

- German translation improved
- Renamed (Giving various things a saner name):
  - Models including their verbose names
  - Form classes
  - Admin classes
  - Manager
- Views split into their respective files, makes it easier to maintain

## [1.19.0] - 2023-04-26

### Changed

- Moved the build process to PEP 621 / pyproject.toml

### Fixed

- Text labels consistency ([#100])

## [1.18.0] - 2023-04-16

### Added

- Russian translation

### Changed

- German translation updated

### Fixed

- Label in AAR Form
- Translation strings ([#94])

## [1.17.1] - 2023-04-13

### Changed

- German translation updated

## [1.17.0] - 2023-03-06

### Added

- Fleet type to SRP links (optional) ([#83])
- SRP details to SRP request form ([#84])

## [1.16.4] - 2022-11-26

### Fixed

- Alliance Character view their SRP request detail error ([#81])

### Added

- SRP link name to request form

### Changed

- Optimized code to check if an SRP link exists when requesting SRP

<!-- Links -->

## [1.16.3] - 2022-09-23

### Added

- `aasrp_load_eve` can run without user interaction with the `--no-input` or
  `--noinput` argument

### Changed

- Made request detail modals a bit larger

## [1.16.2] - 2022-09-15

### Fixed

- User settings are now fetched for the right user

## [1.16.1] - 2022-08-06

### Update Information

**This release includes all changes from [v1.16.0 (YANKED)] as well as the following:**

If you already installed v1.16.0 and successfully ran migrations, please run the
following command **before** updating to this version.

```shell
python manage.py migrate aasrp 0006
```

This will re-set your migrations to the state of v1.15.2, and you can update as you
would normally do from here.

If you haven't installed v1.16.0 yet, you can just update as usual.

### Fixed

- Migration error for MySQL8 (`django.db.utils.OperationalError: (1292, "Incorrect datetime value: '0000-00-00 00:00:00' for column 'comment_time' at row 1")`)
  Thanks to Rhaven (on AA support Discord) for reporting and testing this

### Removed

- Python 3.11 from tests. AA is not tested yet with it, and it's not even stable at
  the moment.

<!-- Links -->

## [1.16.0] - 2022-08-04 [YANKED]

**This release has been yanked from Pypi due to a migration error on systems with
mySQL8**

### Added

- Comment field for accepting SRP requests. This is optional when pending requests
  are accepted, but mandatory when formerly rejected requests are accepted to
  state a reason.
- Request history to the request information window

### Changed

- RGB notations in CSS files modernized
- Bottom border color for changeable payout value for SRP requests that'd been
  rejected. Now it's not that prominent anymore and doesn't look like a pending SRP
  request
- Modal window handling improved
- JS and CSS moved to bundled HTML templates
- Minimum requirements
  - allianceauth>=2.15.1
  - allianceauth-app-utils>=1.14.0
  - django-eveuniverse>=0.16.3

### Removed

- Unused JavaScript
- Deprecated `type` attribute from `script` tags
- Deprecated `type` attribute from `style` tags
- Tests for non-stable version of Alliance Auth

## [1.15.2] - 2022-07-21

### Added

- Tooltip to make it a bit more obvious that SRP payout values can be changed ([#72])

  ![Tooltip: Change SRP Payout Amount]

### Changed

- Moved SRP recalculation to its own function
- Highlight color for SRP amount changed

<!-- Links and images -->

## [1.15.1] - 2022-07-11

### Fixed

- JS order in template

## [1.15.0] - 2022-07-11

### Fixed

- Removed a sneaky `'` in a modal template

### Changed

- Switched to the new notification API
- Using bundled `filterDropDown` JavaScript
- Ajax render template moved to a more logical place
- `x-editable` lib moved to a bundled template
- `x-editable` lib updated to v1.5.3

### Removed

- Unnecessary `{% load static %}` statements from templates
- Unnecessary `{% load humanize %}` statements from templates
- Unused JavaScript and CSS

## [1.14.0] - 2022-06-18

### Cleanup

- Grammar in comments fixed
- Commented and no longer used code removed
- Code cleaned up in general

### Changed

- Always serve JS and CSS locally (GDPR)
- Functions to check if an additional module is installed have been renamed to
  something that makes more sense
- Optimized notification helper to send Discord messages
- Minimum requirements
  - Python (>= 3.8)

## [1.13.4] - 2022-06-14

### Fixed

- Notifications to Discord when using `allianceauth-discordbot`

## [1.13.3] - 2022-06-05

### Fixed

- AttributeError exception in `get_main_character_from_user` when the user doesn't
  have a main character anymore
- Possible RelatedObjectDoesNotExist error in `get_main_for_character`
- Possible RelatedObjectDoesNotExist error in `get_user_for_character`

### Changed

- Logic for Discord PMs changed/optimized. We now check if the user has a
  Discord account registered with Alliance Auth first, so we don't have to do all
  the other checks if the user doesn't

## [1.13.2] - 2022-05-18

### Fixed

- EveCharacter has no userprofile (#62)

### Changed

- HTML for an ajax call result moved to its own template

## [1.13.1] - 2022-03-06

### Fixed

- Reverted JS arrow function back to a normal function, since we need `$(this)` here

## [1.13.0] - 2022-03-02

### Added

- Test suite for AA 3.x and Django 4

### Changed

- Switched to `setup.cfg` as config file, since `setup.py` is deprecated now

### Removed

- Deprecated settings

## [1.12.0] - 2022-02-28

### Fixed

- [Compatibility] AA 3.x / Django 4 :: ImportError: cannot import name
  'ugettext_lazy' from 'django.utils.translation'

## [1.11.2] - 2022-02-26

### Fixed

- Modal windows

## [1.11.1] - 2022-02-25

### Added

- More logging to the Discord message logic

### Fixed

- Enable editable SRP amount field only for pending and rejected requests (#51)
- CSS classes in templates
- Only count approved SRP requests towards the total SRP costs

### Changed

- JavaScript modernised

## [1.11.0] - 2022-02-02

### Changed

- `models.TextChoices` refactored for better code readability
- Using `path` in URL config instead of soon-to-be removed `url`

### Removed

- Outdated management commands. By now everyone should have updated to a version
  where they're no longer needed. No one should have a version that's older than a
  year ...

## [1.10.3] - 2022-01-24

### Fixed

- Don't try to get a character name from a deleted user account. There is none.

### Changed

- Try harder with the Discord messages. (`discordproxy` is the prioritized way to
  send messages to Discord, but if anything fails with it, always try for
  `allianceauth-discordbot` to get the message out)

## [1.10.2] - 2022-01-22

### Added

- Better handling for Discord messages (Prioritise `discordproxy` over
  `allianceauth-discordbot` when both are installed)
- Embedded Discord messages to the SRP team channel, when `discordproxy` is installed

### Fixed

- Import from a module that might not even be there at all, which could have
  resulted in Discord PMs not being delivered

## [1.10.1] - 2022-01-21

### Added

- Access tests

### Changed

- Some minor code optimisations

### Fixed

- Access for users with `manage_srp_requests`

## [1.10.0] - 2022-01-12

### Added

- Discord PMs on SRP accept/reject when `discordproxy` is installed as stand-alone,
  without `aa-discordnotify`

### Changed

- JavaScript: `const` instead of `let` where ever appropriate
- Minimum requirements
  - Alliance Auth v2.9.4

## [1.9.0] - 2022-01-02

### Added

- Workaround for possible bug in AA-Discordbot (#41)

### Changed

- General code cleanup and modernization
- Switched to Alliance Auth App Utils for some helper functions

### Removed

- Non-used code

## [1.8.0] - 2021-11-30

### Changed

- Minimum requirements
  - Python 3.7
  - Alliance Auth v2.9.3

## [1.7.4] - 2021-11-16

### Fixed

- AttributeError ('NoneType' object has no attribute 'id') when, for whatever reason,
  the ship type has been removed from the `EveType` table

### Added

- Versioned static files to prevent browser cache related errors on app updates

### Changed

- Minimum requirements for:
  - Alliance Auth (>= 2.9.0)
  - Django Eveuniverse (>= 0.8.2)
  - Python (>= 3.7)

## [1.7.3] - 2021-10-27

### Fixed

- AttributeError: Resource Killmails not found. Available resources: Alliance,
  Character, Corporation, Universe. This was caused by using AA's ESI provider,
  which has changed. We now use our own ESI provider for everything ESI related.
- Get the sentry username when a creator/reviser has been deleted

## [1.7.2] - 2021-08-18

### Changed

- Improved performance by reducing the number of SQL queries

## [1.7.1] - 2021-07-08

### Added

- Check for compatibility with Python 3.9 and Django 3.2

## [1.7.0] - 2021-07-04

### Added

- [EveTools Killboard] as accepted source for SRP request killmails

<!-- Links -->

## [1.6.1] - 2021-07-01

### Changed

- Masked the `@` symbol in additional information text in the Discord message to the
  SRP team to not accidentally ping in case a Discord ping was copied in there

## [1.6.0] - 2021-06-08

### Changed

- Check for valid zKillboard URL is now done completely via regular expressions.

## [1.5.0] - 2021-05-27

### Added

- Insurance information to SRP request details modal (Only for new SRP requests)

## [1.4.2] - 2021-05-06

### Fixed

- Autocomplete from date/time field removed, so the datepicker works again properly

## [1.4.1] - 2021-05-05

### Fixed

- Using Django application registry instead of directly accessing `INSTALLED_APPS`

## [1.4.0] - 2021-04-20

### Fixed

- IndexError on invalid killmail link

### Changed

- Forms now using form generation via django-bootstrap-form instead of own template
  construct that was falling apart already

## [1.3.3] - 2020-04-13

### Fixed

- Permission decorators (#22)

### Changed

- Using regular expression to determine if we're looking at a killmail link or not

## [1.3.2] - 2021-04-06

### Changed

- Required field hint in forms now has its own template since it is not needed in
  every form to avoid confusion

### Fixed

- Copy to clipboard should only be available for active SRP links

## [1.3.1] - 2021-03-26

### Fixed

- `exception=IndexError('list index out of range')` for Discord notifications on new
  SRP request

## [1.3.0] - 2021-03-26

### Added

- Copy to clipboard for the SRP link in SRP dashboard view
- Copy to clipboard for pilot name in SRP link view

## [1.2.2] - 2021-03-14

### Changed

- Notification functions moved to its own module to avoid code duplications

## [1.2.1] - 2021-03-14

### Fixed

- SRP cost info bar removed from user settings tab

## [1.2.0] - 2021-03-14

### Added

- Option for users to disable notifications for this module. When enabled, no
  notifications will be sent at all. Neither in AA itself nor on Discord (if any of
  the Discord apps are active)
- Check if [AA Discord Notify] is installed, which picks up on notifications in Auth
  and relays them to the respective user as Discord PM. This way, we don't send
  double notifications to the user if [AA-Discordbot] is installed as well.

### Changed

- Enabled paging for SRP link table on dashboard in "View All" mode

## [1.1.0] - 2021-03-02

### Added

- Option to notify the SRP team in their Discord channels about new SRP requests. (You
  need to have [AA-Discordbot] installed and configured to use this option)

## [1.0.1] - 2021-02-09

### Fixed

- Discord PM on approval or reject goes to the reviewer instead of the requester (#11)

## [1.0.0] - 2021-02-06

This has now been tested long enough by my corp, and it's time to fully release the
module now, so here we go ...

> [!IMPORTANT]
>
> If you are updating from an earlier beta-version, please make sure to read through
> this changelog, beginning from the beta-version you were using. You might have to do
> some manual work, so please update step by step.

### Fixed

- An issue where too many notifications where created on when a request was accepted

### Added

- More details to notifications
- Discord notification via PM to the user on SRP request approval or rejection if the
  [AA-Discordbot] is installed

## [0.1.0-beta.16] - 2021-02-06

### Changed

- Migrated SRP request comments (Additional request information and reject information)
  into their own model

### Update Instructions

> [!IMPORTANT]
>
> If you update from v0.1.0-beta.15 or earlier, make sure to read carefully.
>
> In this version, the way the SRP request comments are handled has been changed. It
> is no longer just a simple string in the database table, it is now a proper model.
> So you have to an extra steps to migrate your data.
>
> **This needs to be done right after you have updated AA SRP from a version prior v0.1.0-beta.16.**

#### Migrate SRP request comments

To migrate the comments from SRP requests to their own model, run:
(Make sure you ran migrations before running this command.)

```shell
python manage.py aasrp_migrate_to_comments
```

## [0.1.0-beta.15] - 2021-02-04

### Fixed

- Modal headers

## [0.1.0-beta.14] - 2021-02-02

### Changed

- Form validation has been moved to the form model instead of view, so the person
  requesting SRP doesn't have to restart the whole process again if form validation
  fails
- Form error messages formatted

## [0.1.0-beta.13] - 2021-01-27

### Changed

- EVE/UTC tz handling optimized

## [0.1.0-beta.12] - 2021-01-26

### Fixed

- Panel title for the overview panel in SRP requests view
- Missing modal for "Delete SRP Request" re-added

### Added

- SRP request details modal in "Your SRP Requests" tab on dashboard view
- SRP request status to details modal

## [0.1.0-beta.11] - 2021-01-26

### Changed

- Modals separated into their own templates
- Wrapped datatables in responsive div
- Moved useragent to constants
- JS re-organized

## [0.1.0-beta.10] - 2021-01-11

### Added

- Fleet name to overview in SRP link view

### Fixed

- Module call in init file

## [0.1.0-beta.9] - 2021-01-06

### Added

- Mandatory reason on SRP reject
- Type hints to classes and functions

## [0.1.0-beta.8] - 2021-01-06

### Fixed

- Filter dropdowns for character again -.-

## [0.1.0-beta.7] - 2021-01-06

### Fixed

- Character portrait formatting
- zKillboard link with icon in request detail modal
- Filter dropdowns for character

## [0.1.0-beta.6] - 2021-01-05

### Added

- Character portraits and ship icons

## [0.1.0-beta.5] - 2021-01-05

### Changed

- Ship is now a proper EveType model instead of just a string

### Update Instructions

> [!IMPORTANT]
>
> If you update from v0.1.0-beta.4 or earlier, make sure to read carefully.
>
> In this version, the way the SRP ship is handled has changed. It is no longer just a
> simple string in the database, it is now a proper EveType model. So you have to do
> some extra steps to migrate your data.
>
> **This needs to be done right after you have updated AA SRP from a version prior v0.1.0-beta.5.**

#### Step 1: Install EveUniverse

This should be done automatically with the update, but there is still a bit of
manual work to it. First you need to add the EveUniverse module to your
`INSTALLED_APPS` in your `loca.py`.

- Add `"eveuniverse",` to `INSTALLED_APPS`

#### Step 2: Static Collection and Migration

Now that EveUniverse is installed, you need to run the static collection and
migration. Remember to restart your supervisor afterward.

```shell
python manage.py collectstatic
```

```shell
python manage.py migrate
```

Restart your supervisor services for Auth

#### Step 3: Import Ship Information From ESI

This is where the magic happens. You're now ready to import the ship information
from ESI.

```shell
python manage.py aasrp_load_eve
```

#### Step 4: Migrate Your SRP Data

Now that we have all the needed information, your SRP data needs to be updated. This
is just another simple command.

```shell
python manage.py aasrp_update_db_relations
```

## [0.1.0-beta.4] - 2020-12-28

### Fixed

- Permissions on "Edit AAR Link" view some ajax requests

## [0.1.0-beta.3] - 2020-12-28

- First public beta release

## [0.1.0-beta.2] - 2020-12-28

- Second Beta Test Release

## [0.1.0-beta.1] - 2020-12-28

- First Beta Test Release

<!-- Links -->

[#100]: https://github.com/ppfeufer/aa-srp/pull/100 "Text labels consistency"
[#72]: https://github.com/ppfeufer/aa-srp/issues/72 "[Feature Request] Specify Payout Percentage on approving SRP"
[#81]: https://github.com/ppfeufer/aa-srp/issues/81 "Alliance Character view their SRP request detail error"
[#83]: https://github.com/ppfeufer/aa-srp/issues/83 "[Feature Request] Add Fleet Types to SRP Links"
[#84]: https://github.com/ppfeufer/aa-srp/issues/84 "[Feature Request] Add ARP Link Details to Request Form"
[#94]: https://github.com/ppfeufer/aa-srp/issues/94 "Duplicate i18n lines"
[0.1.0-beta.1]: https://github.com/ppfeufer/aa-srp/commits/v0.1.0-beta.1 "v0.1.0-beta.1"
[0.1.0-beta.10]: https://github.com/ppfeufer/aa-srp/compare/v0.1.0-beta.9...v0.1.0-beta.10 "v0.1.0-beta.10"
[0.1.0-beta.11]: https://github.com/ppfeufer/aa-srp/compare/v0.1.0-beta.10...v0.1.0-beta.11 "v0.1.0-beta.11"
[0.1.0-beta.12]: https://github.com/ppfeufer/aa-srp/compare/v0.1.0-beta.11...v0.1.0-beta.12 "v0.1.0-beta.12"
[0.1.0-beta.13]: https://github.com/ppfeufer/aa-srp/compare/v0.1.0-beta.12...v0.1.0-beta.13 "v0.1.0-beta.13"
[0.1.0-beta.14]: https://github.com/ppfeufer/aa-srp/compare/v0.1.0-beta.13...v0.1.0-beta.14 "v0.1.0-beta.14"
[0.1.0-beta.15]: https://github.com/ppfeufer/aa-srp/compare/v0.1.0-beta.14...v0.1.0-beta.15 "v0.1.0-beta.15"
[0.1.0-beta.16]: https://github.com/ppfeufer/aa-srp/compare/v0.1.0-beta.15...v0.1.0-beta.16 "v0.1.0-beta.16"
[0.1.0-beta.2]: https://github.com/ppfeufer/aa-srp/compare/v0.1.0-beta.1...v0.1.0-beta.2 "v0.1.0-beta.2"
[0.1.0-beta.3]: https://github.com/ppfeufer/aa-srp/compare/v0.1.0-beta.2...v0.1.0-beta.3 "v0.1.0-beta.3"
[0.1.0-beta.4]: https://github.com/ppfeufer/aa-srp/compare/v0.1.0-beta.3...v0.1.0-beta.4 "v0.1.0-beta.4"
[0.1.0-beta.5]: https://github.com/ppfeufer/aa-srp/compare/v0.1.0-beta.2...v0.1.0-beta.5 "v0.1.0-beta.5"
[0.1.0-beta.6]: https://github.com/ppfeufer/aa-srp/compare/v0.1.0-beta.5...v0.1.0-beta.6 "v0.1.0-beta.6"
[0.1.0-beta.7]: https://github.com/ppfeufer/aa-srp/compare/v0.1.0-beta.6...v0.1.0-beta.7 "v0.1.0-beta.7"
[0.1.0-beta.8]: https://github.com/ppfeufer/aa-srp/compare/v0.1.0-beta.7...v0.1.0-beta.8 "v0.1.0-beta.8"
[0.1.0-beta.9]: https://github.com/ppfeufer/aa-srp/compare/v0.1.0-beta.8...v0.1.0-beta.9 "v0.1.0-beta.9"
[1.0.0]: https://github.com/ppfeufer/aa-srp/compare/v0.1.0-beta.4...v1.0.0 "v1.0.0"
[1.0.1]: https://github.com/ppfeufer/aa-srp/compare/v1.0.0...v1.0.1 "v1.0.1"
[1.1.0]: https://github.com/ppfeufer/aa-srp/compare/v1.0.1...v1.1.0 "v1.1.0"
[1.10.0]: https://github.com/ppfeufer/aa-srp/compare/v1.9.0...v1.10.0 "v1.10.0"
[1.10.1]: https://github.com/ppfeufer/aa-srp/compare/v1.10.0...v1.10.1 "v1.10.1"
[1.10.2]: https://github.com/ppfeufer/aa-srp/compare/v1.10.1...v1.10.2 "v1.10.2"
[1.10.3]: https://github.com/ppfeufer/aa-srp/compare/v1.10.2...v1.10.3 "v1.10.3"
[1.11.0]: https://github.com/ppfeufer/aa-srp/compare/v1.10.3...v1.11.0 "v1.11.0"
[1.11.1]: https://github.com/ppfeufer/aa-srp/compare/v1.11.0...v1.11.1 "v1.11.1"
[1.11.2]: https://github.com/ppfeufer/aa-srp/compare/v1.11.1...v1.11.2 "v1.11.2"
[1.12.0]: https://github.com/ppfeufer/aa-srp/compare/v1.11.2...v1.12.0 "v1.12.0"
[1.13.0]: https://github.com/ppfeufer/aa-srp/compare/v1.12.0...v1.13.0 "v1.13.0"
[1.13.1]: https://github.com/ppfeufer/aa-srp/compare/v1.13.0...v1.13.1 "v1.13.1"
[1.13.2]: https://github.com/ppfeufer/aa-srp/compare/v1.13.1...v1.13.2 "v1.13.2"
[1.13.3]: https://github.com/ppfeufer/aa-srp/compare/v1.13.2...v1.13.3 "v1.13.3"
[1.13.4]: https://github.com/ppfeufer/aa-srp/compare/v1.13.3...v1.13.4 "v1.13.4"
[1.14.0]: https://github.com/ppfeufer/aa-srp/compare/v1.13.4...v1.14.0 "v1.14.0"
[1.15.0]: https://github.com/ppfeufer/aa-srp/compare/v1.14.0...v1.15.0 "v1.15.0"
[1.15.1]: https://github.com/ppfeufer/aa-srp/compare/v1.15.0...v1.15.1 "v1.15.1"
[1.15.2]: https://github.com/ppfeufer/aa-srp/compare/v1.15.1...v1.15.2 "v1.15.2"
[1.16.0]: https://github.com/ppfeufer/aa-srp/compare/v1.15.2...v1.16.0 "v1.16.0"
[1.16.1]: https://github.com/ppfeufer/aa-srp/compare/v1.16.0...v1.16.1 "v1.16.1"
[1.16.2]: https://github.com/ppfeufer/aa-srp/compare/v1.16.1...v1.16.2 "v1.16.2"
[1.16.3]: https://github.com/ppfeufer/aa-srp/compare/v1.16.2...v1.16.3 "v1.16.3"
[1.16.4]: https://github.com/ppfeufer/aa-srp/compare/v1.16.3...v1.16.4 "v1.16.4"
[1.17.0]: https://github.com/ppfeufer/aa-srp/compare/v1.16.4...v1.17.0 "v1.17.0"
[1.17.1]: https://github.com/ppfeufer/aa-srp/compare/v1.17.0...v1.17.1 "v1.17.1"
[1.18.0]: https://github.com/ppfeufer/aa-srp/compare/v1.17.1...v1.18.0 "v1.18.0"
[1.19.0]: https://github.com/ppfeufer/aa-srp/compare/v1.18.0...v1.19.0 "v1.19.0"
[1.2.0]: https://github.com/ppfeufer/aa-srp/compare/v1.1.0...v1.2.0 "v1.2.0"
[1.2.1]: https://github.com/ppfeufer/aa-srp/compare/v1.2.0...v1.2.1 "v1.2.1"
[1.2.2]: https://github.com/ppfeufer/aa-srp/compare/v1.2.1...v1.2.2 "v1.2.2"
[1.20.0]: https://github.com/ppfeufer/aa-srp/compare/v1.19.0...v1.20.0 "v1.20.0"
[1.20.0-alpha.1]: https://github.com/ppfeufer/aa-srp/compare/v1.19.0...v1.20.0-alpha.1 "v1.20.0-alpha.1"
[1.20.1]: https://github.com/ppfeufer/aa-srp/compare/v1.20.0...v1.20.1 "v1.20.1"
[1.20.2]: https://github.com/ppfeufer/aa-srp/compare/v1.20.1...v1.20.2 "v1.20.2"
[1.20.3]: https://github.com/ppfeufer/aa-srp/compare/v1.20.2...v1.20.3 "v1.20.3"
[1.20.4]: https://github.com/ppfeufer/aa-srp/compare/v1.20.3...v1.20.4 "v1.20.4"
[1.20.5]: https://github.com/ppfeufer/aa-srp/compare/v1.20.4...v1.20.5 "v1.20.5"
[1.20.6]: https://github.com/ppfeufer/aa-srp/compare/v1.20.5...v1.20.6 "v1.20.6"
[1.20.7]: https://github.com/ppfeufer/aa-srp/compare/v1.20.6...v1.20.7 "v1.20.7"
[1.20.8]: https://github.com/ppfeufer/aa-srp/compare/v1.20.7...v1.20.8 "v1.20.8"
[1.21.0]: https://github.com/ppfeufer/aa-srp/compare/v1.20.8...v1.21.0 "v1.21.0"
[1.3.0]: https://github.com/ppfeufer/aa-srp/compare/v1.2.2...v1.3.0 "v1.3.0"
[1.3.1]: https://github.com/ppfeufer/aa-srp/compare/v1.3.0...v1.3.1 "v1.3.1"
[1.3.2]: https://github.com/ppfeufer/aa-srp/compare/v1.3.1...v1.3.2 "v1.3.2"
[1.3.3]: https://github.com/ppfeufer/aa-srp/compare/v1.3.2...v1.3.3 "v1.3.3"
[1.4.0]: https://github.com/ppfeufer/aa-srp/compare/v1.3.3...v1.4.0 "v1.4.0"
[1.4.1]: https://github.com/ppfeufer/aa-srp/compare/v1.4.0...v1.4.1 "v1.4.1"
[1.4.2]: https://github.com/ppfeufer/aa-srp/compare/v1.4.1...v1.4.2 "v1.4.2"
[1.5.0]: https://github.com/ppfeufer/aa-srp/compare/v1.4.2...v1.5.0 "v1.5.0"
[1.6.0]: https://github.com/ppfeufer/aa-srp/compare/v1.5.0...v1.6.0 "v1.6.0"
[1.6.1]: https://github.com/ppfeufer/aa-srp/compare/v1.6.0...v1.6.1 "v1.6.1"
[1.7.0]: https://github.com/ppfeufer/aa-srp/compare/v1.6.1...v1.7.0 "v1.7.0"
[1.7.1]: https://github.com/ppfeufer/aa-srp/compare/v1.7.0...v1.7.1 "v1.7.1"
[1.7.2]: https://github.com/ppfeufer/aa-srp/compare/v1.7.1...v1.7.2 "v1.7.2"
[1.7.3]: https://github.com/ppfeufer/aa-srp/compare/v1.7.2...v1.7.3 "v1.7.3"
[1.7.4]: https://github.com/ppfeufer/aa-srp/compare/v1.7.3...v1.7.4 "v1.7.4"
[1.8.0]: https://github.com/ppfeufer/aa-srp/compare/v1.7.4...v1.8.0 "v1.8.0"
[1.9.0]: https://github.com/ppfeufer/aa-srp/compare/v1.8.0...v1.9.0 "v1.9.0"
[2.0.0]: https://github.com/ppfeufer/aa-srp/compare/v1.21.0...v2.0.0 "v2.0.0"
[2.0.0-beta.1]: https://github.com/ppfeufer/aa-srp/compare/v1.21.0...v2.0.0-beta.1 "v2.0.0-beta.1"
[2.0.0-beta.2]: https://github.com/ppfeufer/aa-srp/compare/v2.0.0-beta.1...v2.0.0-beta.2 "v2.0.0-beta.2"
[2.0.1]: https://github.com/ppfeufer/aa-srp/compare/v2.0.0...v2.0.1 "v2.0.1"
[2.0.2]: https://github.com/ppfeufer/aa-srp/compare/v2.0.1...v2.0.2 "v2.0.2"
[2.1.0]: https://github.com/ppfeufer/aa-srp/compare/v2.0.2...v2.1.0 "v2.1.0"
[2.1.1]: https://github.com/ppfeufer/aa-srp/compare/v2.1.0...v2.1.1 "v2.1.1"
[2.10.0]: https://github.com/ppfeufer/aa-srp/compare/v2.9.2...v2.10.0 "v2.10.0"
[2.11.0]: https://github.com/ppfeufer/aa-srp/compare/v2.10.0...v2.11.0 "v2.11.0"
[2.12.0]: https://github.com/ppfeufer/aa-srp/compare/v2.11.0...v2.12.0 "v2.12.0"
[2.12.1]: https://github.com/ppfeufer/aa-srp/compare/v2.12.0...v2.12.1 "v2.12.1"
[2.12.2]: https://github.com/ppfeufer/aa-srp/compare/v2.12.1...v2.12.2 "v2.12.2"
[2.12.3]: https://github.com/ppfeufer/aa-srp/compare/v2.12.2...v2.12.3 "v2.12.3"
[2.13.0]: https://github.com/ppfeufer/aa-srp/compare/v2.12.3...v2.13.0 "v2.13.0"
[2.13.1]: https://github.com/ppfeufer/aa-srp/compare/v2.13.0...v2.13.1 "v2.13.1"
[2.13.2]: https://github.com/ppfeufer/aa-srp/compare/v2.13.1...v2.13.2 "v2.13.2"
[2.2.0]: https://github.com/ppfeufer/aa-srp/compare/v2.1.1...v2.2.0 "v2.2.0"
[2.3.0]: https://github.com/ppfeufer/aa-srp/compare/v2.2.0...v2.3.0 "v2.3.0"
[2.3.1]: https://github.com/ppfeufer/aa-srp/compare/v2.3.0...v2.3.1 "v2.3.1"
[2.4.0]: https://github.com/ppfeufer/aa-srp/compare/v2.3.1...v2.4.0 "v2.4.0"
[2.5.0]: https://github.com/ppfeufer/aa-srp/compare/v2.4.0...v2.5.0 "v2.5.0"
[2.5.1]: https://github.com/ppfeufer/aa-srp/compare/v2.5.0...v2.5.1 "v2.5.1"
[2.5.2]: https://github.com/ppfeufer/aa-srp/compare/v2.5.1...v2.5.2 "v2.5.2"
[2.5.3]: https://github.com/ppfeufer/aa-srp/compare/v2.5.2...v2.5.3 "v2.5.3"
[2.5.4]: https://github.com/ppfeufer/aa-srp/compare/v2.5.3...v2.5.4 "v2.5.4"
[2.5.5]: https://github.com/ppfeufer/aa-srp/compare/v2.5.4...v2.5.5 "v2.5.5"
[2.6.0]: https://github.com/ppfeufer/aa-srp/compare/v2.5.5...v2.6.0 "v2.6.0"
[2.6.1]: https://github.com/ppfeufer/aa-srp/compare/v2.6.0...v2.6.1 "v2.6.1"
[2.7.0]: https://github.com/ppfeufer/aa-srp/compare/v2.6.1...v2.7.0 "v2.7.0"
[2.7.1]: https://github.com/ppfeufer/aa-srp/compare/v2.7.0...v2.7.1 "v2.7.1"
[2.7.2]: https://github.com/ppfeufer/aa-srp/compare/v2.7.1...v2.7.2 "v2.7.2"
[2.7.3]: https://github.com/ppfeufer/aa-srp/compare/v2.7.2...v2.7.3 "v2.7.3"
[2.8.0]: https://github.com/ppfeufer/aa-srp/compare/v2.7.3...v2.8.0 "v2.8.0"
[2.8.1]: https://github.com/ppfeufer/aa-srp/compare/v2.8.0...v2.8.1 "v2.8.1"
[2.9.0]: https://github.com/ppfeufer/aa-srp/compare/v2.8.1...v2.9.0 "v2.9.0"
[2.9.1]: https://github.com/ppfeufer/aa-srp/compare/v2.9.0...v2.9.1 "v2.9.1"
[2.9.2]: https://github.com/ppfeufer/aa-srp/compare/v2.9.1...v2.9.2 "v2.9.2"
[3.0.0]: https://github.com/ppfeufer/aa-srp/compare/v2.13.2...v3.0.0 "v3.0.0"
[3.0.0-beta.1]: https://github.com/ppfeufer/aa-srp/compare/v2.13.2...v3.0.0-beta.1 "v3.0.0-beta.1"
[3.0.0-beta.2]: https://github.com/ppfeufer/aa-srp/compare/v2.13.2...v3.0.0-beta.2 "v3.0.0-beta.2"
[3.1.0]: https://github.com/ppfeufer/aa-srp/compare/v3.0.0...v3.1.0 "v3.1.0"
[3.1.1]: https://github.com/ppfeufer/aa-srp/compare/v3.1.0...v3.1.1 "v3.1.1"
[3.1.2]: https://github.com/ppfeufer/aa-srp/compare/v3.1.1...v3.1.2 "v3.1.2"
[3.2.0]: https://github.com/ppfeufer/aa-srp/compare/v3.1.2...v3.2.0 "v3.2.0"
[3.2.1]: https://github.com/ppfeufer/aa-srp/compare/v3.2.0...v3.2.1 "v3.2.1"
[3.3.0]: https://github.com/ppfeufer/aa-srp/compare/v3.2.1...v3.3.0 "v3.3.0"
[3.3.1]: https://github.com/ppfeufer/aa-srp/compare/v3.3.0...v3.3.1 "v3.3.1"
[4.0.0]: https://github.com/ppfeufer/aa-srp/compare/v3.3.1...v4.0.0 "v4.0.0"
[4.1.0]: https://github.com/ppfeufer/aa-srp/compare/v4.0.0...v4.1.0 "v4.1.0"
[4.2.0]: https://github.com/ppfeufer/aa-srp/compare/v4.1.0...v4.2.0 "v4.2.0"
[4.2.1]: https://github.com/ppfeufer/aa-srp/compare/v4.2.0...v4.2.1 "v4.2.1"
[4.2.2]: https://github.com/ppfeufer/aa-srp/compare/v4.2.1...v4.2.2 "v4.2.2"
[4.2.3]: https://github.com/ppfeufer/aa-srp/compare/v4.2.2...v4.2.3 "v4.2.3"
[4.3.0]: https://github.com/ppfeufer/aa-srp/compare/v4.2.3...v4.3.0 "v4.3.0"
[4.4.0]: https://github.com/ppfeufer/aa-srp/compare/v4.3.0...v4.4.0 "v4.4.0"
[5.0.0]: https://github.com/ppfeufer/aa-srp/compare/v4.4.0...v5.0.0 "v5.0.0"
[5.0.1]: https://github.com/ppfeufer/aa-srp/compare/v5.0.0...v5.0.1 "v5.0.1"
[5.1.0]: https://github.com/ppfeufer/aa-srp/compare/v5.0.1...v5.1.0 "v5.1.0"
[5.10.0]: https://github.com/ppfeufer/aa-srp/compare/v5.9.0...v5.10.0 "v5.10.0"
[5.11.0]: https://github.com/ppfeufer/aa-srp/compare/v5.10.0...v5.11.0 "v5.11.0"
[5.11.1]: https://github.com/ppfeufer/aa-srp/compare/v5.11.0...v5.11.1 "v5.11.1"
[5.12.0]: https://github.com/ppfeufer/aa-srp/compare/v5.11.1...v5.12.0 "v5.12.0"
[5.13.0]: https://github.com/ppfeufer/aa-srp/compare/v5.12.0...v5.13.0 "v5.13.0"
[5.14.0]: https://github.com/ppfeufer/aa-srp/compare/v5.13.0...v5.14.0 "v5.14.0"
[5.14.1]: https://github.com/ppfeufer/aa-srp/compare/v5.14.0...v5.14.1 "v5.14.1"
[5.14.2]: https://github.com/ppfeufer/aa-srp/compare/v5.14.1...v5.14.2 "v5.14.2"
[5.2.0]: https://github.com/ppfeufer/aa-srp/compare/v5.1.0...v5.2.0 "v5.2.0"
[5.2.1]: https://github.com/ppfeufer/aa-srp/compare/v5.2.0...v5.2.1 "v5.2.1"
[5.3.0]: https://github.com/ppfeufer/aa-srp/compare/v5.2.1...v5.3.0 "v5.3.0"
[5.4.0]: https://github.com/ppfeufer/aa-srp/compare/v5.3.0...v5.4.0 "v5.4.0"
[5.5.0]: https://github.com/ppfeufer/aa-srp/compare/v5.4.0...v5.5.0 "v5.5.0"
[5.6.0]: https://github.com/ppfeufer/aa-srp/compare/v5.5.0...v5.6.0 "v5.6.0"
[5.6.1]: https://github.com/ppfeufer/aa-srp/compare/v5.6.0...v5.6.1 "v5.6.1"
[5.7.0]: https://github.com/ppfeufer/aa-srp/compare/v5.6.1...v5.7.0 "v5.7.0"
[5.7.1]: https://github.com/ppfeufer/aa-srp/compare/v5.7.0...v5.7.1 "v5.7.1"
[5.8.0]: https://github.com/ppfeufer/aa-srp/compare/v5.7.1...v5.8.0 "v5.8.0"
[5.9.0]: https://github.com/ppfeufer/aa-srp/compare/v5.8.0...v5.9.0 "v5.9.0"
[aa discord notify]: https://gitlab.com/ErikKalkoken/aa-discordnotify "AA Discord Notify"
[aa fleet pings]: https://github.com/ppfeufer/aa-fleetpings "AA Fleet Pings"
[aa-discordbot]: https://github.com/pvyParts/allianceauth-discordbot "AA-Discordbot"
[evetools killboard]: https://kb.evetools.org/ "EveTools Killboard"
[in development]: https://github.com/ppfeufer/aa-srp/compare/v5.14.2...HEAD "In Development"
[keep a changelog]: http://keepachangelog.com/ "Keep a Changelog"
[semantic versioning]: http://semver.org/ "Semantic Versioning"
[tooltip: change srp payout amount]: https://raw.githubusercontent.com/ppfeufer/aa-srp/master/docs/images/changelog/tooltip-change-srp-payout-amount.jpg "Tooltip: Change SRP Payout Amount"
[v1.16.0 (yanked)]: https://github.com/ppfeufer/aa-srp/releases/tag/v1.16.0 "1.16.0 (YANKED)"
